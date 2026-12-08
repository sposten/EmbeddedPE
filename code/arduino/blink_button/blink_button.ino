// blink_button.ino -- non-blocking blink, debounced button, interrupt counter.
// Works on an Arduino UNO (R3/R4) and on ESP32 boards. Change the pins to suit.
// Pro Enough Guide to Embedded Electronics, Section 15.

#if defined(ESP32)
const int LED_PIN = 2;        // many ESP32 dev boards have an LED on GPIO 2
const int BUTTON_PIN = 4;     // button between this pin and GND
#else
const int LED_PIN = LED_BUILTIN;
const int BUTTON_PIN = 2;     // UNO: pins 2 and 3 support external interrupts
#endif

const unsigned long BLINK_MS = 500;
const unsigned long DEBOUNCE_MS = 30;

volatile unsigned long edgeCount = 0;   // shared with the ISR, so volatile

#if defined(ESP32)
void IRAM_ATTR onEdge() { edgeCount++; }   // keep ISRs tiny
#else
void onEdge() { edgeCount++; }
#endif

unsigned long lastBlink = 0;
bool ledOn = false;

int stableState = HIGH;               // released (pull-up)
int lastReading = HIGH;
unsigned long lastChange = 0;
unsigned long presses = 0;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(BUTTON_PIN), onEdge, FALLING);
  Serial.println("blink_button ready");
}

void loop() {
  unsigned long now = millis();

  // 1. Blink without delay(): act only when enough time has passed.
  if (now - lastBlink >= BLINK_MS) {      // subtraction survives millis() rollover
    lastBlink = now;
    ledOn = !ledOn;
    digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
  }

  // 2. Debounce: accept a new state only after it has been stable for DEBOUNCE_MS.
  int reading = digitalRead(BUTTON_PIN);
  if (reading != lastReading) {
    lastChange = now;
    lastReading = reading;
  }
  if (now - lastChange >= DEBOUNCE_MS && reading != stableState) {
    stableState = reading;
    if (stableState == LOW) {
      presses++;
      noInterrupts();                     // copy the shared counter safely
      unsigned long edges = edgeCount;
      interrupts();
      Serial.print("press #");
      Serial.print(presses);
      Serial.print("  raw falling edges seen by ISR: ");
      Serial.println(edges);
    }
  }
}
