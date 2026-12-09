// can_pump.ino -- ESP32 TWAI (CAN) node: the pump controller in the greenhouse project.
// Sends a status frame every second (ID 0x120) and obeys pump commands (ID 0x100).
// Needs an external 3.3 V CAN transceiver (SN65HVD230-class) and 120 ohm termination at
// both ends of the bus. Pro Enough Guide to Embedded Electronics, Sections 22, 23 and 29.
#include "driver/twai.h"

const gpio_num_t CAN_TX = GPIO_NUM_5;   // to transceiver D (TXD)
const gpio_num_t CAN_RX = GPIO_NUM_18;  // from transceiver R (RXD)
const int PUMP_PIN = 26;                // drives the pump MOSFET gate (Section 9)
const uint32_t CMD_ID = 0x100, STATUS_ID = 0x120;

bool pumpOn = false;
uint32_t lastStatus = 0, lastCommand = 0;
const uint32_t COMMAND_TIMEOUT_MS = 30000;  // fail safe: no command for 30 s -> pump off

void setup() {
  Serial.begin(115200);
  pinMode(PUMP_PIN, OUTPUT);
  digitalWrite(PUMP_PIN, LOW);

  twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT(CAN_TX, CAN_RX, TWAI_MODE_NORMAL);
  twai_timing_config_t t = TWAI_TIMING_CONFIG_250KBITS();
  twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
  if (twai_driver_install(&g, &t, &f) != ESP_OK || twai_start() != ESP_OK) {
    Serial.println("TWAI start failed");
    while (true) delay(1000);
  }
  Serial.println("CAN up at 250 kbit/s");
}

void loop() {
  twai_message_t rx;
  while (twai_receive(&rx, 0) == ESP_OK) {          // non-blocking
    if (rx.identifier == CMD_ID && rx.data_length_code >= 1 && !rx.rtr) {
      pumpOn = rx.data[0] == 1;
      lastCommand = millis();
      digitalWrite(PUMP_PIN, pumpOn ? HIGH : LOW);
      Serial.printf("cmd: pump %s\n", pumpOn ? "ON" : "OFF");
    }
  }

  if (pumpOn && millis() - lastCommand > COMMAND_TIMEOUT_MS) {
    pumpOn = false;                                  // lost contact: stop watering
    digitalWrite(PUMP_PIN, LOW);
    Serial.println("command timeout: pump OFF");
  }

  if (millis() - lastStatus >= 1000) {
    lastStatus = millis();
    twai_message_t tx = {};
    tx.identifier = STATUS_ID;
    tx.data_length_code = 4;
    uint16_t flowMlMin = pumpOn ? 850 : 0;          // stand-in for a flow sensor reading
    tx.data[0] = pumpOn;
    tx.data[1] = flowMlMin >> 8;                    // big-endian, documented in the ICD
    tx.data[2] = flowMlMin & 0xFF;
    tx.data[3] = 0;                                 // fault bits
    twai_transmit(&tx, pdMS_TO_TICKS(10));

    twai_status_info_t s = {};
    if (twai_get_status_info(&s) == ESP_OK) {
      if (s.state == TWAI_STATE_BUS_OFF) twai_initiate_recovery();   // see Section 33
      else if (s.state == TWAI_STATE_STOPPED) twai_start();          // recovery finished: restart
    }
  }
}
