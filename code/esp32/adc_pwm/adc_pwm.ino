// adc_pwm.ino -- read a potentiometer (or a divided battery voltage) and set an LED's
// brightness with PWM. Uses the arduino-esp32 3.x LEDC API (ledcAttach / ledcWrite).
// Pro Enough Guide to Embedded Electronics, Section 16.

const int POT_PIN = 34;       // classic ESP32 ADC1 pin (input-only); use ADC1 pins with Wi-Fi on
const int LED_PIN = 2;
const uint32_t PWM_FREQ = 5000;   // 5 kHz: no visible flicker
const uint8_t PWM_BITS = 10;      // duty 0..1023

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);                 // 0..4095
  ledcAttach(LED_PIN, PWM_FREQ, PWM_BITS);  // core 3.x: attach by pin, no channels
}

void loop() {
  // Average 16 readings to tame ADC noise.
  uint32_t sum = 0;
  for (int i = 0; i < 16; i++) sum += analogReadMilliVolts(POT_PIN);  // calibrated mV
  uint32_t mv = sum / 16;

  uint32_t duty = map(mv, 0, 3100, 0, (1 << PWM_BITS) - 1);
  duty = constrain(duty, 0, (1 << PWM_BITS) - 1);
  ledcWrite(LED_PIN, duty);

  Serial.printf("pot = %4u mV  duty = %4u/%u\n", mv, duty, (1 << PWM_BITS) - 1);
  delay(200);
}
