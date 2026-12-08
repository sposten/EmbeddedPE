# EmbeddedPE — The "Pro Enough" Guide to Embedded Electronics: ESP32, Raspberry Pi & Arduino

A friendly, hands-on, zero-gatekeeping guide to building real connected hardware, for students, makers and young engineers: from Ohm's law and 3.3 V vs 5 V to ESP32 deep sleep, MQTT, and the field buses real buildings and machines use, plus RS-485, Zigbee and CAN bus.

## Files in This Repository

- **[`pro-enough-embedded-electronics-guide.md`](pro-enough-embedded-electronics-guide.md)** — Full Markdown source (with Mermaid diagrams, figures, tables and exercises).
- **[`pro-enough-embedded-electronics-guide.html`](pro-enough-embedded-electronics-guide.html)** — Standalone, offline, print-ready HTML handout.
- **[`pro-enough-embedded-electronics-guide.pdf`](pro-enough-embedded-electronics-guide.pdf)** — Ready-to-share PDF version.
- **[`figures/`](figures/)** — SVG figures and `make_figures.py`, the script that regenerates them.
- **[`code/`](code/)** — Every sketch and script in the guide:
  - `code/arduino/` — non-blocking blink + debounced button, I2C scanner (Arduino UNO or ESP32).
  - `code/esp32/` — ADC + PWM, timer + watchdog, the greenhouse climate node (MQTT, deep sleep, pull OTA), Modbus RTU soil reader, bench node (RS-485 + CAN + MQTT bridge), CAN pump controller with failsafe, ESP32-C6/H2 Zigbee temperature sensor.
  - `code/micropython/` — a MicroPython version of the climate node.
  - `code/pi/` — Modbus RTU frames and CRC, CAN bit-timing calculator, python-can monitor with a no-hardware self-test, MQTT alert service, gpiozero example, the Appendix D calculations, and Mosquitto / systemd / Zigbee2MQTT config files.

## What's Inside

1. **Part 1: Embedded Foundations** — What "embedded" means and a 90-second history, MCU vs SBC (Arduino UNO R3/R4/Q, ESP32 family, Pico 2, Raspberry Pi 5) and when to pick which, safety (mains out of scope, lithium batteries, heat, ESD, FCC Part 15 radio rules), and a sensible bench.
2. **Part 2: The Electronics You Actually Need** — Ohm's law and the GPIO current budget, 3.3 V vs 5 V with dividers and MOSFET level shifters, pull-ups and debouncing, regulators, decoupling and batteries, MOSFET switches and flyback diodes, reading datasheets and schematics, and breadboard → perfboard → a first PCB in KiCad.
3. **Part 3: Toolchains and Core Peripherals** — Arduino IDE 2, arduino-cli and PlatformIO (pioarduino), ESP-IDF and MicroPython, Raspberry Pi OS with gpiozero and lgpio, non-blocking code, interrupts and timers, ADC and PWM, UART/I2C/SPI with a logic analyzer, and ESP32 Wi-Fi, BLE, MQTT, deep sleep and OTA.
4. **Part 4: Field Buses** — RS-485 (differential signaling, termination, biasing, direction control), Modbus RTU (frames, function codes, CRC by hand), Zigbee (802.15.4 mesh, roles, Zigbee 3.0/4.0, Zigbee2MQTT and ZHA, ESP32-C6/H2 devices, where Thread and Matter fit), CAN (arbitration, bit timing, CAN FD/XL) and CAN in practice (ESP32 TWAI, MCP2515 on a Pi, SocketCAN and can-utils).
5. **Part 5: The Greenhouse Monitoring Network** — A running project in seven sections: the plan and topic map, a Pi gateway with Mosquitto users, ACLs and systemd, a deep-sleeping ESP32 climate node, an RS-485 Modbus soil probe, Zigbee sensors and a custom ESP32-H2 node, a CAN link to a failsafe pump controller, and Home Assistant / Node-RED dashboards, alerts and OTA rollout.
6. **Part 6: Real-World Embedded** — Reliability (watchdogs, brownouts, ESD, enclosures, conformal coating), IoT security basics (no default passwords, ACLs, segmentation, signed OTA, the UK PSTI regime and EU Cyber Resilience Act), "My board doesn't work, now what?" (power, ground, serial, the multimeter walk, logic analyzer, bus-by-bus checklists), and where to go next.
7. **Appendix A:** The "Pro Enough" Embedded Cheat Sheet (formulas, wiring rules, toolchain, Pi, MQTT, Modbus and SocketCAN commands, first checks).
8. **Appendix B:** A–Z Glossary.
9. **Appendix C:** Where to Learn More (books, official docs and specs, YouTube channels, communities, simulators, sibling guides).
10. **Appendix D:** Answers to the Try It Yourself calculations.

## Build

```bash
~/Claude/pe-guides-kit/.venv/bin/python ~/Claude/pe-guides-kit/build_guide.py pro-enough-embedded-electronics-guide.md
```

Regenerate the figures with:

```bash
uv run --no-project --with numpy --with matplotlib python figures/make_figures.py
```

Check the Appendix D numbers with `python3 code/pi/calcs.py`. The ESP32 sketches compile with arduino-cli and the Espressif Arduino core (tested with core 4.0.0); see each file's header for libraries and board options.

## Read It Online

The latest edition of every guide in the series is at **[proenough.com/guides](https://proenough.com/guides/)**.

## Suggest a Change

Corrections and improvements are welcome. [Open an issue](../../issues/new/choose) to flag a mistake, or send a pull request that edits `pro-enough-embedded-electronics-guide.md` (the HTML and PDF are rebuilt after merging). See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the details.

## License

© 2026 Sam Posten, ProEnough LLC. Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (see [`LICENSE`](LICENSE)). You're free to read, print, share, and adapt it, including for classes and workshops, as long as you credit "Sam Posten, ProEnough LLC (proenough.com)" and share adapted versions under the same license.
