// bench_node.ino -- the greenhouse "potting bench" node (USB powered, always on).
//  * Polls the RS-485 Modbus soil probe every 30 s and publishes JSON to MQTT.
//  * Bridges pump commands from MQTT (greenhouse/pump-1/set = "ON"/"OFF") to CAN ID 0x100,
//    repeating the command every 10 s so the pump controller's 30 s failsafe stays happy.
//  * Publishes the pump controller's CAN status frames (ID 0x120) to MQTT.
// Pro Enough Guide to Embedded Electronics, Sections 27 and 29.
// Library: PubSubClient. Uses the ESP-IDF TWAI driver for CAN.
#include <WiFi.h>
#include <PubSubClient.h>
#include <esp_task_wdt.h>
#include "driver/twai.h"
#include "secrets.h"

#define NODE_ID "bench-1"
const int RS485_RX = 16, RS485_TX = 17, RS485_DE = 4;
const gpio_num_t CAN_TX = GPIO_NUM_5, CAN_RX = GPIO_NUM_18;
const uint8_t SOIL_ID = 1;

WiFiClient net;
PubSubClient mqtt(net);
bool pumpWanted = false;
uint32_t lastSoil = 0, lastCmd = 0, lastMqttTry = 0;

// ---------- Modbus RTU (same as modbus_soil.ino, trimmed) ----------
uint16_t crc16(const uint8_t* b, size_t n) {
  uint16_t c = 0xFFFF;
  for (size_t i = 0; i < n; i++) {
    c ^= b[i];
    for (int k = 0; k < 8; k++) c = (c & 1) ? (c >> 1) ^ 0xA001 : c >> 1;
  }
  return c;
}

int readHolding(uint8_t id, uint16_t start, uint16_t count, uint16_t* out) {
  uint8_t req[8] = {id, 0x03, (uint8_t)(start >> 8), (uint8_t)start,
                    (uint8_t)(count >> 8), (uint8_t)count, 0, 0};
  uint16_t c = crc16(req, 6);
  req[6] = c & 0xFF; req[7] = c >> 8;
  while (Serial2.available()) Serial2.read();
  digitalWrite(RS485_DE, HIGH);
  Serial2.write(req, 8);
  Serial2.flush();
  digitalWrite(RS485_DE, LOW);
  uint8_t r[64]; size_t n = 0, want = 5 + 2 * count;
  uint32_t t0 = millis();
  while (n < want && millis() - t0 < 200) if (Serial2.available()) r[n++] = Serial2.read();
  if (n == 0) return -1;
  if (n >= 5 && (r[1] & 0x80)) {
    if (crc16(r, 3) != (uint16_t)(r[3] | (r[4] << 8))) return -3;
    if (r[0] != id) return -4;
    return -100 - r[2];
  }
  if (n < want) return -2;
  if (crc16(r, n - 2) != (uint16_t)(r[n - 2] | (r[n - 1] << 8))) return -3;
  if (r[0] != id || r[1] != 0x03 || r[2] != 2 * count) return -4;
  for (uint16_t i = 0; i < count; i++) out[i] = (r[3 + 2 * i] << 8) | r[4 + 2 * i];
  return count;
}

// ---------- MQTT ----------
void onMessage(char* topic, byte* payload, unsigned int len) {
  if (len == 2 && memcmp(payload, "ON", 2) == 0) pumpWanted = true;
  if (len == 3 && memcmp(payload, "OFF", 3) == 0) pumpWanted = false;
  lastCmd = 0;                                       // send the new command right away
}

void ensureMqtt() {
  if (mqtt.connected() || millis() - lastMqttTry < 5000) return;
  lastMqttTry = millis();
  if (WiFi.status() != WL_CONNECTED) return;         // WiFi auto-reconnects by itself
  if (mqtt.connect(NODE_ID, MQTT_USER, MQTT_PASSWORD,
                   "greenhouse/" NODE_ID "/status", 1, true, "offline")) {
    mqtt.publish("greenhouse/" NODE_ID "/status", "online", true);
    mqtt.subscribe("greenhouse/pump-1/set");
  }
}

// ---------- CAN ----------
void sendPumpCommand() {
  twai_message_t m = {};
  m.identifier = 0x100;
  m.data_length_code = 1;
  m.data[0] = pumpWanted ? 1 : 0;
  twai_transmit(&m, pdMS_TO_TICKS(10));
}

void pollCan() {
  twai_message_t m;
  while (twai_receive(&m, 0) == ESP_OK) {
    if (m.identifier == 0x120 && m.data_length_code >= 4) {
      char json[96];
      snprintf(json, sizeof(json), "{\"on\":%s,\"flow_ml_min\":%u,\"faults\":%u}",
               m.data[0] ? "true" : "false", (unsigned)((m.data[1] << 8) | m.data[2]), m.data[3]);
      mqtt.publish("greenhouse/pump-1/state", json);
    }
  }
  twai_status_info_t s = {};
  if (twai_get_status_info(&s) != ESP_OK) return;
  if (s.state == TWAI_STATE_BUS_OFF) twai_initiate_recovery();
  else if (s.state == TWAI_STATE_STOPPED) twai_start();   // recovery finished: restart
}

void setup() {
  Serial.begin(115200);
  pinMode(RS485_DE, OUTPUT);
  digitalWrite(RS485_DE, LOW);
  Serial2.begin(9600, SERIAL_8N1, RS485_RX, RS485_TX);

  twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT(CAN_TX, CAN_RX, TWAI_MODE_NORMAL);
  twai_timing_config_t t = TWAI_TIMING_CONFIG_250KBITS();
  twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
  twai_driver_install(&g, &t, &f);
  twai_start();

  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setCallback(onMessage);

  esp_task_wdt_config_t wdt = {.timeout_ms = 30000, .idle_core_mask = 0, .trigger_panic = true};
  esp_task_wdt_reconfigure(&wdt);                    // reboot if loop() hangs for 30 s
  esp_task_wdt_add(NULL);
}

void loop() {
  esp_task_wdt_reset();
  ensureMqtt();
  mqtt.loop();
  pollCan();

  if (lastCmd == 0 || millis() - lastCmd >= 10000) {
    lastCmd = millis();
    sendPumpCommand();
  }

  if (millis() - lastSoil >= 30000 || lastSoil == 0) {
    lastSoil = millis();
    uint16_t r[3];
    int n = readHolding(SOIL_ID, 0x0000, 3, r);
    char json[112];
    if (n == 3)
      snprintf(json, sizeof(json), "{\"moisture\":%.1f,\"t\":%.1f,\"ec\":%u}",
               r[0] / 10.0, (int16_t)r[1] / 10.0, r[2]);
    else
      snprintf(json, sizeof(json), "{\"error\":%d}", n);
    mqtt.publish("greenhouse/soil-1/soil", json);
  }
}
