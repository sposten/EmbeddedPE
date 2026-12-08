// zigbee_temp.ino -- ESP32-C6 / ESP32-H2 as a Zigbee end device (temperature sensor).
// Based on the pattern of Espressif's Zigbee_Temperature_Sensor example (arduino-esp32 3.x).
// Arduino IDE: Tools > Zigbee mode: "Zigbee ED (end device)",
//              Tools > Partition Scheme: "Zigbee 4MB with spiffs".
// Pro Enough Guide to Embedded Electronics, Sections 21 and 28.
#ifndef ZIGBEE_MODE_ED
#error "Select Tools > Zigbee mode: Zigbee ED (end device)"
#endif
#include "Zigbee.h"

#define TEMP_ENDPOINT 10
const uint8_t BOOT_BUTTON = BOOT_PIN;

ZigbeeTempSensor zbTemp = ZigbeeTempSensor(TEMP_ENDPOINT);

void setup() {
  Serial.begin(115200);
  pinMode(BOOT_BUTTON, INPUT_PULLUP);

  zbTemp.setManufacturerAndModel("ProEnough", "GreenhouseTemp");
  zbTemp.setMinMaxValue(-20, 60);
  zbTemp.setTolerance(0.5);
  Zigbee.addEndpoint(&zbTemp);

  if (!Zigbee.begin()) {                 // joins (or rejoins) a network that permits joining
    Serial.println("Zigbee failed to start, rebooting");
    ESP.restart();
  }
  Serial.print("Joining");
  while (!Zigbee.connected()) { Serial.print('.'); delay(200); }
  Serial.println(" joined");

  zbTemp.setReporting(1, 300, 0.5);      // report every 1..300 s, or on a 0.5 C change
}

void loop() {
  float t = temperatureRead();           // chip's internal sensor: swap in a real probe
  zbTemp.setTemperature(t);
  zbTemp.report();

  // Hold BOOT for 3 s to leave the network and factory-reset (re-pair).
  if (digitalRead(BOOT_BUTTON) == LOW) {
    delay(3000);
    if (digitalRead(BOOT_BUTTON) == LOW) Zigbee.factoryReset();
  }
  delay(10000);
}
