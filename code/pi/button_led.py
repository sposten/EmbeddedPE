#!/usr/bin/env python3
"""gpiozero on a Raspberry Pi: a button toggles an LED, with debouncing built in.

LED (with a 270 ohm resistor) on GPIO17, button between GPIO27 and GND.
    python3 button_led.py
Pro Enough Guide to Embedded Electronics, Section 14.
"""
from signal import pause

from gpiozero import LED, Button

led = LED(17)
button = Button(27, pull_up=True, bounce_time=0.03)   # internal pull-up, 30 ms debounce

button.when_pressed = led.toggle
print("Press the button (Ctrl+C to quit)")
pause()
