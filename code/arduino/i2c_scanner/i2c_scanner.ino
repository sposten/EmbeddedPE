// i2c_scanner.ino -- list every device that ACKs on the I2C bus.
// Pro Enough Guide to Embedded Electronics, Sections 17 and 33.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  delay(1000);
#if defined(ESP32)
  Wire.begin(21, 22);        // SDA, SCL: classic ESP32 defaults; change for your board
#else
  Wire.begin();              // UNO: A4 = SDA, A5 = SCL
#endif
  Wire.setClock(100000);     // start slow (100 kHz standard mode)
}

void loop() {
  int found = 0;
  Serial.println("Scanning 0x08..0x77");
  for (uint8_t addr = 0x08; addr <= 0x77; addr++) {
    Wire.beginTransmission(addr);
    uint8_t err = Wire.endTransmission();   // 0 = ACK, 2 = NACK on address
    if (err == 0) {
      Serial.print("  found device at 0x");
      if (addr < 16) Serial.print('0');
      Serial.println(addr, HEX);
      found++;
    } else if (err == 4) {
      Serial.print("  unknown error at 0x");
      Serial.println(addr, HEX);
    }
  }
  if (found == 0) Serial.println("  nothing found: check power, GND, SDA/SCL swap, pull-ups");
  Serial.println();
  delay(5000);
}
