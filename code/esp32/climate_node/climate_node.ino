// climate_node.ino -- ESP32 greenhouse climate node.
// Wakes from deep sleep, reads a BME280 over I2C, publishes JSON to MQTT, checks for an
// OTA update request, then sleeps again. Pro Enough Guide to Embedded Electronics, §18 and §26.
//
// Libraries: PubSubClient (Nick O'Leary), Adafruit BME280 Library (+ Adafruit Unified Sensor).
#include <WiFi.h>
#include <Wire.h>
#include <PubSubClient.h>
#include <Adafruit_BME280.h>
#include <HTTPUpdate.h>
#include "secrets.h"            // copy secrets.example.h to secrets.h; never commit secrets.h

#define FW_VERSION       "1.0.0"
#define NODE_ID          "climate-1"
const uint64_t SLEEP_US = 5ULL * 60ULL * 1000000ULL;  // 5 minutes
const int SDA_PIN = 21, SCL_PIN = 22;

RTC_DATA_ATTR uint32_t bootCount = 0;   // survives deep sleep (not power loss)

WiFiClient net;
PubSubClient mqtt(net);
Adafruit_BME280 bme;
String otaUrl;                          // set by a retained message on greenhouse/ota/<node>

void goToSleep() {
  mqtt.disconnect();
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);
  esp_sleep_enable_timer_wakeup(SLEEP_US);
  esp_deep_sleep_start();               // never returns; next wake runs setup() again
}

bool connectWiFi(uint32_t timeoutMs) {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  uint32_t start = millis();
  while (WiFi.status() != WL_CONNECTED) {
    if (millis() - start > timeoutMs) return false;
    delay(100);
  }
  return true;
}

void onMessage(char* topic, byte* payload, unsigned int len) {
  // Expected payload: "<version> <url>", e.g. "1.0.1 http://192.0.2.10:8000/climate-1.0.1.bin"
  String msg;
  for (unsigned int i = 0; i < len; i++) msg += (char)payload[i];
  int sp = msg.indexOf(' ');
  if (sp > 0 && msg.substring(0, sp) != FW_VERSION) otaUrl = msg.substring(sp + 1);
}

void setup() {
  Serial.begin(115200);
  bootCount++;

  Wire.begin(SDA_PIN, SCL_PIN);
  bool sensorOk = bme.begin(0x76, &Wire) || bme.begin(0x77, &Wire);
  float t = NAN, h = NAN, p = NAN;
  if (sensorOk) {
    t = bme.readTemperature();          // deg C
    h = bme.readHumidity();             // %RH
    p = bme.readPressure() / 100.0F;    // hPa
  }

  if (!connectWiFi(10000)) {
    Serial.println("Wi-Fi failed; sleeping");
    goToSleep();
  }

  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setCallback(onMessage);
  // Last will: if we drop off unexpectedly, the broker marks us offline.
  if (!mqtt.connect(NODE_ID, MQTT_USER, MQTT_PASSWORD,
                    "greenhouse/" NODE_ID "/status", 1, true, "offline")) {
    Serial.printf("MQTT failed, state %d; sleeping\n", mqtt.state());
    goToSleep();
  }
  mqtt.publish("greenhouse/" NODE_ID "/status", "online", true);

  char json[160];
  if (sensorOk) {
    snprintf(json, sizeof(json),
             "{\"t\":%.2f,\"rh\":%.1f,\"p\":%.1f,\"boot\":%lu,\"rssi\":%d,\"fw\":\"%s\",\"ok\":true}",
             t, h, p, (unsigned long)bootCount, WiFi.RSSI(), FW_VERSION);
  } else {
    snprintf(json, sizeof(json),
             "{\"t\":null,\"rh\":null,\"p\":null,\"boot\":%lu,\"rssi\":%d,\"fw\":\"%s\",\"ok\":false}",
             (unsigned long)bootCount, WiFi.RSSI(), FW_VERSION);
  }
  mqtt.publish("greenhouse/" NODE_ID "/climate", json);
  Serial.println(json);

  // Give the broker a moment to deliver any retained OTA request.
  mqtt.subscribe("greenhouse/ota/" NODE_ID);
  uint32_t start = millis();
  while (millis() - start < 500) { mqtt.loop(); delay(10); }

  if (otaUrl.length() > 0) {
    Serial.println("OTA requested: " + otaUrl);
    mqtt.publish("greenhouse/" NODE_ID "/ota", "updating");
    mqtt.loop();
    delay(50);                                                 // flush status before closing MQTT
    mqtt.disconnect();
    WiFiClient otaNet;
    httpUpdate.rebootOnUpdate(true);
    t_httpUpdate_return r = httpUpdate.update(otaNet, otaUrl); // reboots on success
    Serial.printf("OTA result %d: %s\n", r, httpUpdate.getLastErrorString().c_str());
  }

  mqtt.loop();
  delay(50);                            // let the last packets leave
  goToSleep();
}

void loop() {}                           // never reached: setup() always ends in deep sleep
