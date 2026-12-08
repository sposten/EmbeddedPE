// modbus_soil.ino -- ESP32 as a Modbus RTU master over RS-485 (MAX3485-class transceiver).
// Reads three holding registers from a soil probe and prints them.
// Pro Enough Guide to Embedded Electronics, Sections 19, 20 and 27.
//
// Wiring: ESP32 TX2 -> DI, RX2 <- RO, DE_RE_PIN -> DE and /RE tied together,
//         transceiver A/B to the bus, 120 ohm terminators at both ends of the bus.
// The register map below is typical of low-cost RS-485 soil probes; CHECK YOURS.

const int RX_PIN = 16, TX_PIN = 17, DE_RE_PIN = 4;
const uint32_t BAUD = 9600;              // many probes ship at 4800 or 9600, 8N1
const uint8_t SLAVE_ID = 1;

uint16_t crc16(const uint8_t* buf, size_t len) {   // Modbus CRC-16, poly 0xA001, init 0xFFFF
  uint16_t crc = 0xFFFF;
  for (size_t i = 0; i < len; i++) {
    crc ^= buf[i];
    for (int b = 0; b < 8; b++) crc = (crc & 1) ? (crc >> 1) ^ 0xA001 : crc >> 1;
  }
  return crc;
}

// Returns number of registers read, or a negative error code.
int readHolding(uint8_t id, uint16_t start, uint16_t count, uint16_t* out) {
  uint8_t req[8] = {id, 0x03, (uint8_t)(start >> 8), (uint8_t)start,
                    (uint8_t)(count >> 8), (uint8_t)count, 0, 0};
  uint16_t c = crc16(req, 6);
  req[6] = c & 0xFF;                     // CRC goes low byte first
  req[7] = c >> 8;

  while (Serial2.available()) Serial2.read();       // flush stale bytes
  digitalWrite(DE_RE_PIN, HIGH);                    // driver on: we talk
  Serial2.write(req, sizeof(req));
  Serial2.flush();                                  // wait until the last stop bit is out
  digitalWrite(DE_RE_PIN, LOW);                     // driver off: we listen

  const size_t expected = 5 + 2 * count;            // id, fc, bytecount, data, crc(2)
  uint8_t resp[64];
  size_t n = 0;
  uint32_t start_ms = millis();
  while (n < expected && millis() - start_ms < 200) {
    if (Serial2.available()) resp[n++] = Serial2.read();
  }
  if (n == 0) return -1;                             // timeout: wiring, A/B swap, baud, id
  if (n >= 5 && (resp[1] & 0x80)) {                  // possible 5-byte Modbus exception frame
    uint16_t got = resp[3] | (resp[4] << 8);
    if (crc16(resp, 3) != got) return -3;            // CRC error, not a valid exception
    if (resp[0] != id) return -4;
    return -100 - resp[2];                           // verified Modbus exception code
  }
  if (n < expected) return -2;                       // short frame
  uint16_t got = resp[n - 2] | (resp[n - 1] << 8);
  if (crc16(resp, n - 2) != got) return -3;          // CRC error: noise, termination
  if (resp[0] != id || resp[1] != 0x03 || resp[2] != 2 * count) return -4;
  for (uint16_t i = 0; i < count; i++) out[i] = (resp[3 + 2 * i] << 8) | resp[4 + 2 * i];
  return count;
}

void setup() {
  Serial.begin(115200);
  pinMode(DE_RE_PIN, OUTPUT);
  digitalWrite(DE_RE_PIN, LOW);
  Serial2.begin(BAUD, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  uint16_t regs[3];
  int r = readHolding(SLAVE_ID, 0x0000, 3, regs);
  if (r == 3) {
    float moisture = regs[0] / 10.0;               // % volumetric water content
    float temp = (int16_t)regs[1] / 10.0;          // signed, deg C
    uint16_t ec = regs[2];                         // uS/cm
    Serial.printf("moisture %.1f %%  temp %.1f C  EC %u uS/cm\n", moisture, temp, ec);
  } else {
    Serial.printf("Modbus error %d\n", r);
  }
  delay(2000);
}
