// timer_watchdog.ino -- a 1 kHz hardware-timer interrupt plus the task watchdog (core 3.x/4.x API).
// Pro Enough Guide to Embedded Electronics, Sections 15 and 31.
#include <esp_task_wdt.h>
hw_timer_t *timer = nullptr;
volatile uint32_t ticks = 0;
void IRAM_ATTR onTimer() { ticks++; }
void setup() {
  Serial.begin(115200);
  timer = timerBegin(1000000);              // 1 MHz timer clock: 1 tick = 1 us
  timerAttachInterrupt(timer, &onTimer);
  timerAlarm(timer, 1000, true, 0);         // fire every 1000 us, auto-reload, forever
  esp_task_wdt_config_t cfg = {.timeout_ms = 8000, .idle_core_mask = 0, .trigger_panic = true};
  esp_task_wdt_reconfigure(&cfg);
  esp_task_wdt_add(NULL);
}
void loop() { Serial.println(ticks); esp_task_wdt_reset(); delay(1000); }
