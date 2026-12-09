# climate_node.py -- MicroPython version of the greenhouse climate node (ESP32 or Pico 2 W).
# Dependency-free: reads a TMP36-type analog temperature sensor on the ADC.
# Copy to the board as main.py with: mpremote cp climate_node.py :main.py
# Needs umqtt.simple:  mpremote mip install umqtt.simple
# Pro Enough Guide to Embedded Electronics, Sections 13 and 26.
import json
import time

import machine
import network
from umqtt.simple import MQTTClient

import secrets   # secrets.py on the board: WIFI_SSID, WIFI_PASSWORD, MQTT_HOST, MQTT_USER, MQTT_PASSWORD

NODE = "climate-mp"
SLEEP_MS = 5 * 60 * 1000
adc = machine.ADC(machine.Pin(34))        # ESP32 ADC1 pin; on a Pico use machine.ADC(26)
if hasattr(adc, "atten"):
    adc.atten(machine.ADC.ATTN_11DB)      # ESP32: full ~0-3.1 V range


def read_temp_c():
    # TMP36: 10 mV per degree C with a 500 mV offset.
    # ESP32 provides calibrated read_uv(); RP2 (Pico 2 W) uses read_u16() against 3.3 V.
    if hasattr(adc, "read_uv"):
        uv = sum(adc.read_uv() for _ in range(16)) // 16
    else:
        uv = sum(adc.read_u16() for _ in range(16)) * 3_300_000 // (16 * 65535)
    return (uv / 1000 - 500) / 10


def connect_wifi(timeout_s=10):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(secrets.WIFI_SSID, secrets.WIFI_PASSWORD)
    t0 = time.ticks_ms()
    while not wlan.isconnected():
        if time.ticks_diff(time.ticks_ms(), t0) > timeout_s * 1000:
            return None
        time.sleep_ms(100)
    return wlan


def main():
    temp = read_temp_c()
    wlan = connect_wifi()
    if wlan:
        try:
            c = MQTTClient(NODE, secrets.MQTT_HOST, user=secrets.MQTT_USER,
                           password=secrets.MQTT_PASSWORD, keepalive=30)
            c.connect()
            topic = f"greenhouse/{NODE}/climate".encode()
            payload = json.dumps({"t": round(temp, 2), "rssi": wlan.status("rssi")}).encode()
            c.publish(topic, payload)
            c.disconnect()
        except OSError as e:
            print("MQTT error", e)
        wlan.disconnect()
        wlan.active(False)
        time.sleep_ms(50)                  # let CYW43/Wi-Fi settle before deep sleep
    machine.deepsleep(SLEEP_MS)            # wakes by resetting and running main.py again


main()
