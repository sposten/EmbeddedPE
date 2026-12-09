# The "Pro Enough" Guide to Embedded Electronics: ESP32, Raspberry Pi & Arduino

**By Sam Posten, ProEnough LLC** · [proenough.com](https://proenough.com) · Edition 1.0 (December 2026) · Free under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

*...plus RS-485, Zigbee and CAN bus.*

Welcome! Somewhere near you right now, a few dollars' worth of silicon is quietly running a thermostat, a washing machine, a garage door, a bike computer or a greenhouse fan. Nobody calls those things "computers," but that's exactly what they are: small, cheap, single-minded computers glued to the physical world through wires, sensors, motors and radios. That's **embedded electronics**, and it's one of the most satisfying corners of engineering, because the code you write makes something *move*, *light up* or *report back* from the real world.

This guide is for students, makers and young engineers who can use a computer and have seen a terminal, but who have never been told how all the pieces fit together. Being **Pro Enough** here means: you can pick the right board for a job, wire it without letting the smoke out, read enough of a datasheet and a schematic to know what a part wants, get code onto it with a real toolchain, talk to sensors over UART, I2C and SPI, put it on Wi-Fi and MQTT, run it on a battery, and when it doesn't work (it won't, at first) find out why with a multimeter and a logic analyzer instead of by guessing. You don't need to design a radio, write a real-time operating system or know every register of every chip. You need to be comfortable enough to build, debug and ship.

We also go where most beginner guides stop: the **field buses** that real buildings, farms, factories and cars use. **RS-485** with Modbus RTU carries readings from soil probes and energy meters across a hundred meters of cable. **Zigbee** knits battery-powered sensors into a self-healing mesh. **CAN bus** lets nodes shout over each other on a noisy pair of wires and still agree on who wins. They sound intimidating; each one is a weekend of learning once someone explains the rules.

**Part 1** covers what "embedded" means, how to pick between Arduino, ESP32, the Raspberry Pi Pico and the Raspberry Pi, safety and your bench. **Part 2** is the electronics you actually need: Ohm's law, 3.3 V vs 5 V, pull-ups, power, transistors, datasheets, schematics and a first PCB in KiCad. **Part 3** is the toolchains and peripherals: Arduino IDE, PlatformIO, ESP-IDF, MicroPython, Python on the Pi, GPIO, interrupts, ADC, PWM, UART, I2C, SPI, Wi-Fi, MQTT, deep sleep and OTA. **Part 4** covers RS-485 and Modbus, Zigbee, and CAN. **Part 5** is one running project, **the Greenhouse Monitoring Network**: ESP32 sensor nodes, an RS-485 Modbus soil sensor, Zigbee sensors through a Raspberry Pi coordinator, a short CAN link to a pump controller, all landing in MQTT on a Pi with a dashboard and alerts. **Part 6** is reliability, security, the "My board doesn't work, now what?" playbook and where to go next. All the code lives in the guide's repository under `code/`.

*Last updated: December 2026. Board revisions, prices, library versions and toolchain releases move fast (Raspberry Pi prices rose several times in 2026 because of memory costs); check the current datasheet, docs and price before you buy or build.*

---

## Part 1: Embedded Foundations

### 1. What "Embedded" Means (And the 90-Second History Lesson)

Your laptop is a **general-purpose** computer: it runs whatever you install, it has a screen and keyboard, and if it crashes you reboot it and grumble. An **embedded system** is a computer built into something else to do one job, usually without a screen, often on a battery, and often for years without anyone touching it. The microwave's keypad controller, the chip in a wireless thermometer and the box that monitors a greenhouse are all embedded systems.

Three things make embedded work different from writing apps:

- **It touches the physical world.** Your code reads voltages, times pulses and switches currents. A bug can mean a pump that never turns off, not just a stack trace.
- **Resources are tight.** A typical microcontroller has hundreds of kilobytes of RAM, not gigabytes. A battery-powered one may spend 99.9% of its life asleep.
- **Nobody is watching.** It has to recover from power cuts, dropped Wi-Fi and its own bugs without a human pressing a button.

The good news is that the modern toolkit is friendlier than it has ever been. Boards cost a few dollars, the tools are free, and the community has answered almost every beginner question somewhere.

#### The 90-second history

1. **1971: the microprocessor.** Intel's 4004, built for a Japanese calculator, put a CPU on one chip. Within a few years, chips like the Intel 8048 and 8051 added memory and I/O on the same die: the **microcontroller** was born, and it disappeared into keyboards, cars and appliances.
2. **1980s–1990s: the embedded boom.** Microchip's PIC and Atmel's AVR families made microcontrollers cheap and flash-programmable. Cars gained dozens of controllers, and Bosch's **CAN bus** (introduced in 1986) let them talk. Factories standardized on **RS-485** and **Modbus** (Modicon, 1979) for wiring sensors and controllers together.
3. **2005: Arduino.** A team at the Interaction Design Institute Ivrea in Italy wanted art and design students to build interactive things without an electrical engineering degree. They wrapped an AVR chip in a friendly board, a simple editor and a library that hid the registers. It worked spectacularly: "Arduino" became the word for hobby microcontrollers.
4. **2012: the Raspberry Pi.** A credit-card Linux computer meant to get kids programming became the default brain for robots, home servers and gateways.
5. **2016: the ESP32.** Espressif's chip put dual cores, Wi-Fi and Bluetooth on a module that cost a few dollars, and the Internet of Things went from "expensive add-on" to "why wouldn't it have Wi-Fi?"
6. **2021 onward: the Pico and the RISC-V wave.** Raspberry Pi designed its own microcontroller (RP2040, then RP2350 in 2024), Espressif moved many chips to RISC-V cores, and in October 2025 Qualcomm agreed to acquire Arduino, launching the UNO Q, a board with both a Linux processor and a microcontroller.

The arc is clear: each step made it cheaper and easier for one person to build something that used to take a company.

#### The "Pro Enough" embedded toolbelt

| Layer | What you'll learn | Where |
| :--- | :--- | :--- |
| Electronics | Ohm's law, logic levels, pull-ups, power, transistors, datasheets | Part 2 |
| Toolchains | Arduino IDE 2, arduino-cli, PlatformIO, ESP-IDF, MicroPython, Python on Pi | Part 3 |
| Peripherals | GPIO, interrupts, timers, ADC, PWM, UART, I2C, SPI | Part 3 |
| Networking | Wi-Fi, BLE, MQTT, deep sleep, OTA | Part 3 |
| Field buses | RS-485 + Modbus RTU, Zigbee, CAN | Part 4 |
| Systems | Gateways, dashboards, reliability, security | Parts 5–6 |

> **Try It Yourself (5 mins):** Walk around your home and list five things that probably contain a microcontroller. For each one, guess: does it have a radio? Is it on a battery? What would happen if its code froze? (The answers tell you a lot about what "reliability" means in Section 31.)

### 2. MCU vs SBC: Arduino, ESP32, Pico or Raspberry Pi?

The single most useful decision you'll make is **microcontroller or single-board computer**. Get that right and the rest of the project is easier.

#### Two kinds of brain

A **microcontroller (MCU)** is one chip with a CPU, a little RAM, flash memory for your program, and lots of peripherals (timers, ADCs, serial ports) built in. It runs *your* program directly, with no operating system or with a tiny real-time one. It boots in milliseconds, draws milliamps (or microamps asleep), and its timing is predictable to the microsecond. It can't run a web browser or a database.

A **single-board computer (SBC)**, like the Raspberry Pi 5, is a full computer: a multi-core application processor, gigabytes of RAM, an SD card or SSD, and Linux. It runs Python, databases, web servers and Docker. It takes tens of seconds to boot, draws watts, and Linux can pause your program at any moment to do something else, so it's poor at microsecond timing. Pull the power without shutting down and you can corrupt the SD card.

The analogy: an MCU is a **light switch with a brain**, an SBC is a **small office PC**. Many good systems use both: MCUs at the edge doing the physical work, an SBC in the middle collecting data and talking to people. That's exactly the shape of the greenhouse project in Part 5.

![Block diagram of a generic microcontroller board: a central MCU chip connected to a USB-to-serial bridge and USB connector, a 3.3 V regulator fed from USB 5 V, a crystal, a reset and boot button, an onboard LED, and pin headers grouped as power pins, GPIO, ADC inputs, UART, I2C and SPI.](figures/fig_board_blocks.svg)

*Figure 1. What's on a typical development board. The MCU is the brain; everything else (regulator, USB bridge, buttons, headers) exists to make it easy to power, program and wire up.*

#### The usual suspects

| Board | Brain | Radio | Logic | Programming | Best for |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Arduino UNO R3** | AVR ATmega328P, 16 MHz, 2 KB RAM | None | 5 V | Arduino C++ | Learning, 5 V shields, simple I/O |
| **Arduino UNO R4 (Minima/WiFi)** | Renesas RA4M1 Arm Cortex-M4 | WiFi model adds an ESP32-S3 | 5 V | Arduino C++ | Modern UNO, keeps the shield form factor |
| **ESP32 (classic, S3)** | Dual-core Xtensa, 240 MHz, ~500 KB RAM | Wi-Fi + Bluetooth | 3.3 V | Arduino, ESP-IDF, MicroPython | Wi-Fi sensors, MQTT, cameras (S3) |
| **ESP32-C3 / C6 / H2** | RISC-V single core | C3: Wi-Fi + BLE; C6: Wi-Fi 6 + BLE + 802.15.4; H2: BLE + 802.15.4 | 3.3 V | Arduino, ESP-IDF | Low cost (C3), Zigbee/Thread devices (C6, H2) |
| **Raspberry Pi Pico 2 / 2 W** | RP2350: two Arm Cortex-M33 or two RISC-V cores, 520 KB RAM | 2 W: Wi-Fi + BLE | 3.3 V | MicroPython, C/C++ SDK, Arduino | Precise I/O (PIO), low cost, teaching |
| **Raspberry Pi 5** | Quad-core Arm Cortex-A76, 1–16 GB RAM | Wi-Fi + Bluetooth | 3.3 V GPIO | Linux, Python, anything | Gateways, dashboards, cameras, heavy compute |
| **Arduino UNO Q** | Qualcomm Linux processor + STM32 MCU | Wi-Fi + Bluetooth | 3.3 V | Arduino App Lab, Arduino IDE | Linux and real-time on one board |

Prices are deliberately left out of the table: as a rough guide, ESP32 and Pico boards cost a few dollars to around \$15, Arduino boards \$20–\$50, and a Raspberry Pi 5 with power supply and storage anywhere from about \$80 to well over \$200 depending on RAM. Memory shortages pushed Pi prices up repeatedly through 2026, so check the current price before you plan a fleet of them.

#### When to pick which

```mermaid
flowchart TD
    A["What does the device need to do?"] --> B{"Run Linux, a database, a web UI or a camera pipeline?"}
    B -- Yes --> C["Raspberry Pi 5 (or similar SBC)"]
    B -- No --> D{"Needs Wi-Fi or Bluetooth?"}
    D -- Yes --> E{"Zigbee or Thread too?"}
    E -- Yes --> F["ESP32-C6 (or H2 without Wi-Fi)"]
    E -- No --> G["ESP32 / ESP32-S3 / C3"]
    D -- No --> H{"5 V shields or a classroom kit?"}
    H -- Yes --> I["Arduino UNO R4 or R3"]
    H -- No --> J["Raspberry Pi Pico 2"]
```

*Figure 2. A first-pass board picker. Real projects often combine two branches: MCUs at the edge, a Pi in the middle.*

Some honest opinions:

- **The ESP32 is the default for anything connected.** It's cheap, fast, well supported in Arduino and has Wi-Fi and Bluetooth built in. Pick the variant for the radio you need.
- **The Arduino UNO is the best teacher, not the best value.** Its 5 V logic and huge ecosystem of shields and tutorials make it forgiving. For a finished product, an ESP32 or Pico usually does more for less.
- **The Pico is the timing champion.** Its PIO (programmable I/O) blocks are tiny state machines that can bit-bang almost any protocol with exact timing, and MicroPython on it is a joy.
- **The Pi is a computer, so treat it like one.** It needs a proper power supply, a clean shutdown, updates and backups. Use it for the jobs only a computer can do.

> [!TIP]
> **Can't decide?** Buy two ESP32 development boards (one classic or S3, one C6) and a Raspberry Pi. That trio covers every example in this guide.

> **Try It Yourself (5 mins):** Use the flowchart on three projects: (a) a doorbell that sends a phone notification, (b) a camera that recognizes birds at a feeder, (c) a 5 V LED strip controller for a school robotics club. Write down your pick and one reason for each. Compare with Appendix D.

### 3. Safety First: Mains, Batteries, Heat, ESD and Radio Rules

Low-voltage electronics is one of the safest hobbies there is. The 3.3 V and 5 V in this guide can't hurt you through your skin. What *can* hurt you, or your house, is a short list worth reading once.

> [!WARNING]
> **Mains voltage is out of scope.** Never wire 120 V or 230 V AC by hand to switch a pump, heater or light. Use a **certified, enclosed** product controlled by low voltage (a smart plug, a contactor in a listed enclosure, or a relay module with proper certification) and have a licensed electrician do any fixed wiring. Everything in this guide runs from USB, a low-voltage DC adapter, or a battery.

#### Batteries, especially lithium

Lithium-ion and lithium-polymer (LiPo) cells pack a lot of energy. Shorted, punctured, overcharged or over-discharged, they can vent, catch fire and reignite.

- Use cells with a **protection circuit** and chargers designed for them (a TP4056-class charger module with protection, or a board with a built-in charger). Never charge a LiPo from a bare 5 V supply.
- Don't charge unattended on a bed or carpet. A metal tin or a ceramic tile is a fine charging spot.
- Store at roughly half charge, away from heat. Retire any cell that is puffy, dented or hot.
- AA alkaline and NiMH cells are boring and safe: for a first battery project, boring is good.

#### Shorts and hot parts

- A **short circuit** across a USB port or a bench supply can melt a breadboard jumper in seconds. A bench supply with a **current limit** set to a sensible value (say 200–500 mA for a small board) is the best safety tool you can buy.
- **Linear regulators** turn the extra voltage into heat. A small regulator dropping 12 V to 3.3 V at 300 mA turns about 2.6 W into heat and can burn a finger. Section 8 shows the math.
- Soldering irons sit around 300–400 °C. Use a stand, solder in a ventilated area, and wash your hands after handling leaded solder.

#### ESD: the invisible killer

Walking across carpet can charge you to thousands of volts. You won't feel a zap below about 3,000 V, but a CMOS input can be damaged by much less. **Electrostatic discharge (ESD)** damage is sneaky: a part may work, but weirdly, or fail weeks later. Touch a grounded metal object before handling boards, keep boards in their anti-static bags, and consider a cheap wrist strap and mat. Section 31 covers ESD protection in your designs.

#### Radio: use modules as sold

Wi-Fi, Bluetooth, Zigbee and the other radios in this guide work in license-free **ISM** bands (mostly 2.4 GHz). In the US, devices like these fall under **FCC Part 15**: they may not cause harmful interference and must accept interference. Pre-certified modules (the metal-can ESP32 modules, the Pi's radio) carry their own approval, so the rule for hobbyists is simple: **use the module as sold, with its approved antenna, and don't modify the radio settings beyond what the vendor's software allows** (no cranking transmit power past the legal limit, no swapping in high-gain antennas). Selling a product is a different matter: that needs its own testing and labeling, and other countries have their own rules.

#### Data and privacy

A sensor that sends data off your property is a privacy question. Keep your experiments to your own stuff, don't point cameras or microphones at neighbors, and keep secrets out of your code (Section 32).

> **Try It Yourself (3 mins):** Find the charger or battery-management chip on any board or battery pack you own (look for "TP4056", "charger" or "BMS" in its listing or silkscreen). Write down its maximum charge current and the cell type it's meant for. If you can't find either, that pack doesn't go in a project.

### 4. Setting Up Your Bench

You don't need a lab. You need a small, well-chosen kit, a laptop and a clear corner of a table.

#### The starter kit

| Item | Why | Rough cost |
| :--- | :--- | :--- |
| 2 × ESP32 dev boards (one classic or S3, one C6) | The workhorses of this guide | \$5–\$15 each |
| Raspberry Pi 5 (or a Pi 4 you already own), official PSU, microSD or SSD | The gateway in Part 5 | Check current pricing |
| Full-size breadboard + jumper wires | Prototyping without solder | \$5–\$15 |
| Resistor and capacitor assortment, a few LEDs, pushbuttons | Every circuit uses them | \$10–\$20 |
| 2N7000 or BSS138 MOSFETs, 2N2222 transistors, 1N4148 and 1N5819 diodes | Switching and protection (Section 9) | A few dollars |
| BME280 (or SHT31/SHT4x) temperature/humidity module, I2C | First sensor | \$3–\$10 |
| USB-to-serial adapter (3.3 V) | Talking to anything with a UART | \$5–\$10 |
| 2 × MAX3485 or similar 3.3 V RS-485 modules + a USB-RS485 adapter | Part 4 and 5 | \$3–\$10 each |
| 2 × SN65HVD230 CAN transceiver modules | Part 4 and 5 | \$3–\$8 each |
| USB Zigbee coordinator (e.g. Home Assistant Connect ZBT-2 or a Sonoff dongle) | Part 4 and 5 | \$20–\$50 |

Buy from distributors and reputable sellers when you can: clone modules are usually fine, but counterfeit chips exist, and a known-good part saves hours of debugging.

#### The measuring tools

- **Digital multimeter (DMM):** the most important tool you'll own. You need DC volts, resistance, continuity beep, and DC current in the mA range. A \$25–\$60 auto-ranging meter from a known brand beats a \$10 mystery meter. Section 33 teaches the "multimeter walk."
- **Logic analyzer:** a USB dongle that records digital signals on 8 or more channels so you can *see* UART, I2C, SPI and CAN traffic. Cheap 8-channel 24 MHz analyzers work with the free, open-source **PulseView** (sigrok); higher-end analyzers come with their own polished software. This is the tool that turns "it doesn't work" into "the sensor never sends an ACK."
- **Bench power supply with current limit:** optional at first (USB works), essential once you power motors or test batteries.
- **Oscilloscope:** nice to have. A logic analyzer covers digital problems; a scope shows analog ones like ringing, noise and slow edges. Entry-level digital scopes have become very affordable.

#### Hand tools

Wire strippers, flush cutters, small screwdrivers, tweezers, a temperature-controlled soldering iron, solder (lead-free or leaded, your choice; wash hands either way), flux, and solder wick. Safety glasses when clipping leads: they fly.

#### Software on the laptop

You'll install the toolchains in Part 3. For now, make sure you have:

- A terminal you're comfortable in (the Pro Enough New User's Guide to Linux covers terminals, and works on macOS too).
- **Python 3** and **uv** (a fast Python package and project manager): `curl -LsSf https://astral.sh/uv/install.sh | sh` on macOS and Linux.
- **Git**, so your firmware has history (the Pro Enough Guide to Git & GitHub goes deeper).
- On Windows, the USB-serial driver for your board's bridge chip if it doesn't appear as a COM port (common bridges are the CP210x, CH340 and the ESP32-S3's built-in USB).

#### Organize like an engineer

Label your parts drawers, keep a paper or digital lab notebook (what you wired, what you measured, what you changed), and keep every project in a Git repo from day one. Future-you debugging at midnight will thank present-you.

> **Try It Yourself (5 mins):** Set your multimeter to DC volts and measure a AA battery, then a USB port (with a cut-up USB cable or a USB breakout: red is +5 V, black is ground). Then switch to continuity and touch the probes together to hear the beep. Write the readings in your lab notebook: page one.

## Part 2: The Electronics You Actually Need

### 5. Ohm's Law, Power and the GPIO Current Budget

You can get surprisingly far in embedded work with one equation and one habit. The equation is Ohm's law. The habit is asking "how much current?" before you connect anything.

#### Voltage, current, resistance

Think of a water system. **Voltage** ($V$, volts) is pressure: the push. **Current** ($I$, amps) is flow: how much charge moves per second. **Resistance** ($R$, ohms, $\Omega$) is how narrow the pipe is. They're tied together by **Ohm's law**:

$$
V = I \times R \qquad I = \frac{V}{R} \qquad R = \frac{V}{I}
$$

And **power** ($P$, watts) is how fast energy is turned into heat or work:

$$
P = V \times I = I^2 R = \frac{V^2}{R}
$$

Two rules for circuits: current going into a junction equals current coming out (nothing piles up), and the voltages around any loop add up to zero (every volt the supply pushes is dropped somewhere).

#### Worked example: the LED resistor

An LED is a diode: once it turns on, it holds a roughly fixed **forward voltage** across itself (about 2 V for red, about 3 V for blue and white) and lets through as much current as the rest of the circuit allows. Without a resistor, it lets through *too much*. So you add a series resistor to set the current.

A red LED ($V_F \approx 2.0$ V) on a 3.3 V ESP32 pin, aiming for 5 mA:

$$
R = \frac{V_{\text{supply}} - V_F}{I} = \frac{3.3 - 2.0}{0.005} = 260\ \Omega
$$

The nearest standard value is 270 Ω. Modern LEDs are bright at 2–5 mA; you rarely need the 20 mA old tutorials use. The resistor dissipates $P = I^2 R = 0.005^2 \times 270 \approx 7$ mW, far below a standard 1/4 W resistor's rating.

#### The GPIO current budget

A **GPIO** (general-purpose input/output) pin is a tiny switch that connects your wire to the supply (output high) or to ground (output low). Tiny is the key word. Every chip's datasheet lists how much current a pin can **source** (push out when high) or **sink** (pull in when low), and a total for the whole chip.

| Chip | Per-pin guidance | Notes |
| :--- | :--- | :--- |
| ATmega328P (UNO R3) | 40 mA absolute maximum, ~20 mA recommended | Total package limits apply too |
| ESP32 family | Drive strength configurable, roughly 20–40 mA | Check the "drive capability" table for your variant |
| RP2350 (Pico 2) | Configurable 2/4/8/12 mA drive | Total GPIO current is limited too; check the datasheet |
| Raspberry Pi GPIO | Keep it to a few mA per pin | No official high-current rating; treat pins as signals only |

The practical rule: **GPIO pins are for signals, not for power.** An LED at a few mA is fine. A motor, a relay coil, a buzzer at 30 mA or a strip of LEDs needs a transistor or a driver (Section 9). "Absolute maximum" in a datasheet means "beyond here it may break," not "safe to run here."

#### Series and parallel, in one paragraph

Resistors in series add: $R = R_1 + R_2$. Resistors in parallel combine to less than the smallest: $1/R = 1/R_1 + 1/R_2$, so two 10 kΩ in parallel make 5 kΩ. That's all you need to read most hobby schematics.

> **Try It Yourself (5 mins):** Compute the series resistor for (a) a blue LED ($V_F$ = 3.0 V) on a 5 V Arduino pin at 4 mA, (b) a green LED ($V_F$ = 2.2 V) on a 3.3 V pin at 2 mA. Round each to a standard E12 value (10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82 times a power of ten). Answers in Appendix D.

### 6. Voltage Levels: 3.3 V vs 5 V, Dividers and Level Shifters

The most common way beginners kill a board isn't a dramatic short. It's plugging a 5 V signal into a 3.3 V pin and wondering why the chip feels warm.

#### What "high" and "low" actually mean

A digital input doesn't see "1" and "0"; it sees a voltage and decides. Datasheets give thresholds:

- **$V_{IH}$** (input high): the input reliably reads 1 above this.
- **$V_{IL}$** (input low): reliably 0 below this.
- **$V_{OH}$ / $V_{OL}$**: what an output actually produces when high or low (under load, a bit less than the rails).

For 3.3 V CMOS parts, $V_{IH}$ is commonly around 0.7 × VDD (about 2.3 V) and $V_{IL}$ around 0.3 × VDD (about 1 V); check your part. Between them is a no-man's-land where the input may read either and may even oscillate.

Two consequences:

1. **5 V into 3.3 V is dangerous.** Most 3.3 V chips (ESP32, Pico, Raspberry Pi) are *not* 5 V tolerant. Their inputs have protection diodes to the 3.3 V rail; push 5 V in and current flows through those diodes into the rail, which can damage the pin or the chip. A few parts are 5 V tolerant; the datasheet says so explicitly when they are. Assume not.
2. **3.3 V into 5 V often works, but not always.** A 5 V ATmega328P needs about 3 V for a reliable high at 5 V supply (0.6 × VCC), so 3.3 V usually works with little margin. Some 5 V parts (classic 74HC logic at 5 V, some LCD modules) want 3.5 V or more: then you need a shifter.

#### Option 1: the voltage divider (one direction, down only)

Two resistors in series split a voltage in proportion:

$$
V_{\text{out}} = V_{\text{in}} \times \frac{R_2}{R_1 + R_2}
$$

To bring a 5 V output down for a 3.3 V input, pick $R_1$ = 1 kΩ (top) and $R_2$ = 2 kΩ (bottom): $5 \times 2/3 = 3.33$ V. Higher values (10 kΩ and 20 kΩ) waste less current but slow fast edges, because the input's tiny capacitance charges through them. For UART at 115,200 baud, 1k/2k or 2.2k/3.3k is a good choice. The same divider is how you measure a battery voltage that's higher than your ADC's range (Section 16).

#### Option 2: a level shifter (both directions)

Bidirectional signals like I2C need a shifter that works both ways. The classic circuit is one N-channel MOSFET (BSS138 or 2N7000) per line, with a pull-up resistor on each side.

![Left: a voltage divider with 1 kilohm on top and 2 kilohm on the bottom turning a 5 V signal into 3.3 V. Right: a bidirectional MOSFET level shifter with the gate tied to 3.3 V, source on the 3.3 V side with a 10 kilohm pull-up to 3.3 V, and drain on the 5 V side with a 10 kilohm pull-up to 5 V.](figures/fig_divider_levelshift.svg)

*Figure 3. Two ways across the 3.3 V / 5 V border. The divider is one-way and cheap; the MOSFET shifter is two-way and is what most "logic level converter" boards contain.*

How the MOSFET shifter works, in three cases:

- **Nobody pulls low:** both pull-ups hold their sides high (3.3 V and 5 V). The MOSFET's gate and source are both at 3.3 V, so it's off.
- **The 3.3 V side pulls low:** the source drops to 0 V, the gate (3.3 V) is now above the source, the MOSFET turns on, and pulls the 5 V side low too.
- **The 5 V side pulls low:** the MOSFET's built-in body diode drags the source down until the MOSFET turns on and finishes the job.

It's elegant, cheap, and fine up to a few hundred kHz. For fast push-pull signals (SPI at many MHz, WS2812 LED data), use a dedicated buffer chip like a 74AHCT125 (a 5 V chip that accepts 3.3 V inputs as high) or a TXB0108-style auto-direction translator, chosen for the signal type.

> [!CAUTION]
> **Check the ground.** Level shifting only works when both sides share a common ground. Two boards powered from different supplies with no ground wire between them is the number one "my signals are garbage" mistake (Section 33).

> **Try It Yourself (5 mins):** You need to read a 5 V sensor output on an ESP32 and you have a 10 kΩ resistor. What value of $R_2$ (bottom) gives about 3.0–3.3 V out? If you only have 10 kΩ resistors, how could you make a 2/3 divider from three of them? Answers in Appendix D.

### 7. Pull-Ups, Pull-Downs, Buttons and Debouncing

Ask a beginner to wire a button to a GPIO pin and you'll usually see one wire from the pin to the button and one from the button to 3.3 V. It works... sometimes. The rest of the time, the pin reads random garbage. Here's why.

#### Floating inputs

A CMOS input has extremely high resistance: it barely draws any current. When nothing drives it, it **floats**, picking up whatever stray charge is nearby (your hand, the mains hum in the room). A floating pin can read high, low, or toggle rapidly. Every input must always be connected to *something* with a defined voltage.

The fix is a **pull-up** resistor (to the supply) or **pull-down** resistor (to ground). The resistor gently holds the pin at a known level; the button overpowers it when pressed.

- **Pull-up + button to ground** (the common pattern): released reads 1, pressed reads 0. "Active low." It's common because most chips have internal pull-ups you can turn on in code.
- **Pull-down + button to supply:** released reads 0, pressed reads 1.

Every MCU in this guide has internal pull-ups (typically tens of kΩ) you enable in software:

```cpp
pinMode(BUTTON_PIN, INPUT_PULLUP);   // Arduino: released = HIGH, pressed = LOW
```

```python
from machine import Pin                       # MicroPython
button = Pin(14, Pin.IN, Pin.PULL_UP)
```

Weak internal pull-ups are fine for buttons next to the board. For long wires, noisy environments or buses like I2C, use an external resistor (4.7–10 kΩ) for a stronger, more predictable pull.

> [!NOTE]
> **A few pins are special.** On ESP32 chips, some pins are "strapping pins" that set the boot mode as the chip comes out of reset, and on the classic ESP32, GPIO 34–39 are input-only with no internal pull-ups. Check your board's pin notes before choosing a button pin. On the RP2350, read the datasheet's errata about the internal pull-down behavior before relying on it; an external pull-down resistor of a few kΩ sidesteps the issue.

#### Bounce

Mechanical switches don't close cleanly. The contacts bounce for a millisecond or several, so one press looks like a burst of presses to a chip that can read a pin millions of times per second.

![A plot of switch voltage against time over 15 milliseconds. The signal starts at 3.3 V, then rattles between 0 and 3.3 V several times over about 3 milliseconds before settling at 0 V. A second trace shows the debounced output changing once, 5 milliseconds after the signal settles.](figures/fig_debounce.svg)

*Figure 4. One button press, as the pin sees it. The debounced signal changes once, after the contacts have stopped bouncing.*

Two common fixes:

- **Software:** accept a new state only after it has been stable for, say, 20–50 ms. Section 15 shows a non-blocking version.
- **Hardware:** an RC filter (e.g. 10 kΩ and 100 nF, a time constant of 1 ms) plus a Schmitt-trigger input smooths the bounce out. Useful for interrupts and noisy industrial inputs.

#### Open-drain outputs

Some outputs can only pull low; they let go (float) to signal high and rely on a pull-up. That's called **open-drain** (or open-collector). It lets several devices share one wire safely: if any of them pulls low, the line is low, and nobody fights. I2C (Section 17) and many "alert" and "interrupt" pins on sensors work this way, which is why they need pull-ups.

> **Try It Yourself (5 mins):** Wire a button between a GPIO and ground with **no** pull-up, and print the pin state 10 times a second. Wave your hand near the wire. Then enable `INPUT_PULLUP` and repeat. The difference is the whole lesson.

### 8. Powering Things Properly: Regulators, Decoupling, Batteries, Grounds

Half of all "weird" embedded bugs are power bugs. A brownout during a Wi-Fi transmit, a sagging battery or a noisy motor can make perfect code behave strangely.

#### Regulators: linear vs switching

Your MCU wants a steady 3.3 V, but your source might be USB (5 V), a lithium cell (3.0–4.2 V), or a 12 V adapter. A **regulator** makes the difference.

- A **linear regulator** (LDO, low-dropout) burns the extra voltage as heat. Simple, quiet and cheap. Its waste is $P = (V_{\text{in}} - V_{\text{out}}) \times I$. From 5 V to 3.3 V at 250 mA: $1.7 \times 0.25 = 0.43$ W, fine for a small package. From 12 V to 3.3 V at 300 mA: $8.7 \times 0.3 = 2.6$ W, which is far too much for a small LDO and will cook it. It also needs a minimum **dropout** voltage: an LDO with 0.3 V dropout can't make 3.3 V from a battery that has sagged to 3.4 V.
- A **switching regulator** (buck to step down, boost to step up, buck-boost for both) chops the input with an inductor and is typically 85–95% efficient. Use one for big drops or battery-powered designs. It's a bit noisier, which matters for sensitive analog work.

#### The ESP32's thirst

An ESP32 idling draws tens of mA, but a Wi-Fi transmit burst can pull several hundred mA for a moment. If the supply or its wires can't keep up, the voltage dips, the chip's **brownout detector** trips, and it resets: the infamous `Brownout detector was triggered` message. The fix is power, not code: a regulator rated for at least 500 mA, short thick wires, and a bulk capacitor (100–470 µF) near the board.

#### Decoupling capacitors

Every digital chip draws current in sharp spikes as its transistors switch. The wires from the regulator have inductance and can't deliver spikes instantly, so the local voltage wobbles. A **decoupling capacitor** (usually 100 nF ceramic) placed right at each chip's power pin acts as a tiny local reservoir. Dev boards and sensor modules already have them; when you design your own board, put a 100 nF next to every power pin plus a larger 10 µF nearby. "Right next to" matters: a few millimeters, not a few centimeters.

#### Batteries

| Chemistry | Nominal voltage | Notes |
| :--- | :--- | :--- |
| Alkaline AA (×2 or ×3) | 1.5 V each, falling as it drains | Cheap, safe, but voltage sags steadily |
| NiMH AA (×3) | 1.2 V each | Rechargeable, flat discharge curve |
| Li-ion/LiPo single cell | 3.7 V nominal, 4.2 V full, ~3.0 V empty | Needs a protection circuit and proper charger |
| LiFePO4 single cell | 3.2 V nominal, 3.6 V full | Safer chemistry, nearly flat 3.2 V: can feed a 3.3 V system almost directly |

Battery life in hours is roughly capacity (mAh) divided by average current (mA). A 2,000 mAh cell feeding a board that averages 0.5 mA lasts about 4,000 hours, about five and a half months, in theory; real life (self-discharge, regulator quiescent current, cold weather) takes a bite out of that. Section 18 shows how deep sleep gets the average down.

#### Grounds

Every signal is a voltage measured *relative to ground*. If two boards don't share a ground, their signals are meaningless to each other. Connect grounds between every board that exchanges signals (except across deliberately isolated links). Keep high-current returns (motors, LED strips) on their own thick wire back to the supply, joining the logic ground at one point, so the motor's current doesn't flow through your sensor's ground and shift its readings.

> **Try It Yourself (5 mins):** A node runs from 12 V through an LDO to 3.3 V and averages 80 mA. How many watts does the LDO burn? Would a buck converter at 90% efficiency be better, and how much input power would it draw? Answers in Appendix D.

### 9. Driving Loads: Transistors, MOSFETs and Relays

Your GPIO pin can whisper; a pump needs a shout. A transistor is the megaphone.

#### The low-side MOSFET switch

The workhorse circuit is an **N-channel MOSFET** as a **low-side switch**: the load goes between the positive supply and the MOSFET's drain, the source goes to ground, and your GPIO drives the gate. Gate high: the MOSFET conducts and the load runs. Gate low: it's off.

![Schematic of a low-side MOSFET switch: +12 V feeds the load (a pump or fan), whose other end goes to the MOSFET drain; the source goes to ground shared with the MCU. The MCU GPIO drives the gate through a 100 ohm resistor, with a 100 kilohm pull-down from gate to ground. A flyback diode sits across the load with its cathode toward +12 V.](figures/fig_mosfet_switch.svg)

*Figure 5. A low-side MOSFET switch. The pull-down keeps the load off while the MCU boots; the diode protects against the inductive kick.*

Three details matter:

- **Logic-level MOSFET.** The gate needs enough voltage to turn fully on. Many power MOSFETs need 10 V. Choose one whose datasheet specifies a low $R_{DS(on)}$ at $V_{GS}$ = 2.5 V or 3.3 V (look for "logic level" and check the graph, not just the threshold voltage $V_{GS(th)}$, which is only where it *starts* to conduct).
- **Gate pull-down** (about 100 kΩ). While the MCU boots, its pins float; the pull-down keeps the load off.
- **Flyback diode.** Motors, solenoids, relays and pump coils are **inductors**: they resist sudden changes in current. Switch one off and it generates a voltage spike (easily tens of volts) that can kill the MOSFET. A diode across the load, pointing back toward the supply (cathode to +), gives that current a safe loop. A 1N4148 is fine for a small relay coil; a Schottky like the 1N5819 suits bigger motors.

For a small load (a 50 mA buzzer), a cheap NPN bipolar transistor like the 2N2222 with a 1 kΩ base resistor works too. For anything above an amp, a MOSFET wastes far less power.

#### Relays and the mains line

A **relay** is a switch flipped by an electromagnet. It isolates the switched circuit from your electronics. Relay modules for hobbyists are common; for anything connected to mains, see the warning in Section 3: use a certified, enclosed product. A relay module on a breadboard is fine for switching a 12 V pump, not a wall-powered heater.

#### Motors, servos, LEDs

- **DC motors:** need direction and speed control? Use an H-bridge driver module rated for your motor's stall current.
- **Hobby servos:** give them their own 5 V supply (they spike to an amp when they start) and share ground; the signal pin is a 50 Hz PWM pulse from your MCU (Section 16).
- **Addressable LED strips** (WS2812-type): 5 V power, a level shifter for the data line, a big capacitor at the strip, and a fuse sized to the supply. Sixty LEDs at full white can pull over 3 A.

> **Try It Yourself (5 mins):** Look up the datasheet of an IRLZ44N and an IRF540N MOSFET. For each, find $R_{DS(on)}$ at $V_{GS}$ = 4–5 V. Which one would you trust with a 3.3 V gate drive, and why is neither ideal? Then find one MOSFET specified at $V_{GS}$ = 2.5 V. (Discussion in Appendix D.)

### 10. Reading a Datasheet and a Schematic

Datasheets are long and intimidating. You don't read them; you **interrogate** them. Here's the order the pros use.

#### Datasheet: what to read first

1. **Page 1 (features and summary):** what the part does, supply range, interface, package. Thirty seconds tells you whether it's even the right part.
2. **Absolute maximum ratings:** the cliff edge. Never design up to these.
3. **Recommended operating conditions:** where it's meant to live: supply voltage, temperature.
4. **Electrical characteristics:** the tables of thresholds ($V_{IH}$, $V_{IL}$), supply current (active and sleep), timing and accuracy, with min/typ/max columns. **Design to min and max, not typical.**
5. **Pin description:** which pin is which, which need pull-ups, which are open-drain, which must not be left floating.
6. **Typical application circuit:** often the single most valuable figure. Copy it, decoupling capacitors and all.
7. **Interface and register map:** the I2C address, the commands, the register layout. This is where your driver code comes from.
8. **Errata** (a separate document for MCUs): bugs in the silicon, with workarounds. Read it before you blame your own code.

#### A worked skim: a temperature/humidity sensor

Take a BME280-style sensor module. Page 1 says it measures humidity, pressure and temperature, runs from roughly 1.7–3.6 V, and speaks I2C and SPI. The pin table says the address pin selects between two I2C addresses (0x76 or 0x77). The electrical table gives sleep current in the sub-µA range and current during measurement in the µA range. The recommended circuit shows decoupling capacitors. That's enough to wire it and pick a library; you'll come back for the register map only if you write your own driver.

#### Reading a schematic

A **schematic** shows *connections*, not physical layout. Symbols you'll meet:

| Symbol | Meaning |
| :--- | :--- |
| Zigzag or rectangle labeled with ohms | Resistor |
| Two parallel lines (one curved = polarized) | Capacitor |
| Triangle with a bar | Diode (current flows toward the bar); with arrows out, an LED |
| Three-legged symbol with an arrow | Transistor (BJT or MOSFET) |
| Rectangle with numbered pins | An IC (chip) |
| Upward arrow or bar labeled VCC, 3V3, +5V | A power rail |
| Downward triangle or stacked lines | Ground |
| A name label on a wire (SDA, TX, EN) | Net label: all wires with the same name are connected |

Two habits make schematics readable: follow the **net labels** (they're invisible wires), and find the **power** first (where does 3.3 V come from, what does it feed). Then trace one signal from the MCU to the connector.

> [!TIP]
> **Use the board's own schematic.** Every reputable dev board publishes one. When a pin "doesn't work," the schematic often shows it's wired to an onboard LED, a strapping resistor or the flash chip.

> **Try It Yourself (10 mins):** Download the schematic for a board you own (search "<board name> schematic PDF"). Find (a) the regulator part number and its maximum current from its datasheet, (b) which GPIO drives the onboard LED, and (c) whether the USB bridge chip has its own regulator. Write the answers in your notebook.

### 11. Breadboard to Perfboard to Your First PCB in KiCad

Every project goes through the same three stages. Knowing when to move on saves a lot of frustration.

#### Stage 1: the breadboard

A **solderless breadboard** is perfect for trying ideas: rows of five holes are connected underneath, and the long rails along the sides carry power and ground. Its weaknesses: jumpers fall out, contacts get loose, long wires pick up noise, and it can't take more than about an amp. Use it to prove a circuit works, then move on. Tips: run power and ground rails on both sides, keep wires short and flat, and color-code (red for power, black for ground, other colors for signals).

#### Stage 2: perfboard or stripboard

**Perfboard** (holes with isolated pads) or **stripboard** (holes joined in copper strips you cut where needed) lets you solder a permanent version without designing a board. Plug the dev board into female headers so you can swap it, solder screw terminals for field wiring, and you have a device that survives being carried to the greenhouse.

#### Stage 3: a printed circuit board (PCB)

When you need several copies, smaller size, or reliability, design a PCB. **KiCad** is the free, open-source tool the community has standardized on; KiCad 10 was released in March 2026 with regular point releases since. The flow:

```mermaid
flowchart LR
    A["Schematic"] --> B["Footprints + ERC"]
    B --> C["Layout + DRC"]
    C --> D["Gerbers + BOM"]
    D --> E["Fab, then solder"]
```

*Figure 6. The KiCad flow. ERC (electrical rules check) and DRC (design rules check) are your automated reviewers: never skip them.*

A first board that's worth making: a **carrier board** for an ESP32 dev module with screw terminals, a 5 V buck regulator, an RS-485 transceiver and a CAN transceiver. That's the greenhouse node in Part 5. Practical first-board advice:

- Start from a dev module, not a bare chip: the module already contains the RF design, crystal and flash.
- Use **2-layer** boards with a ground pour on the bottom. Keep power traces wide (0.5 mm or more for a few hundred mA; use a trace-width calculator).
- Place **decoupling capacitors** first, right next to the pins they serve.
- Keep the ESP32 module's antenna end hanging off the board edge or over a cutout with no copper underneath. The module's datasheet shows the keep-out area.
- Add **test points** and labels for every power rail and bus, and a few mounting holes.
- Prefer through-hole or larger surface-mount parts (0805 or 1206) for hand soldering.
- Check every footprint against the real part's datasheet: the most common first-board mistake is a mirrored or wrong footprint.

Many board houses make small 2-layer boards cheaply in a week or two, and many offer assembly too. Upload the Gerbers, check the online preview, and order five.

> **Try It Yourself (20 mins):** Install KiCad, start a new project, and draw a schematic with an LED, a 270 Ω resistor and a 2-pin connector. Run ERC, assign footprints, open the PCB editor, place the three parts, route two traces and run DRC. You've done the whole flow once; everything else is more of the same.

## Part 3: Toolchains and Core Peripherals

### 12. Arduino IDE 2, arduino-cli and PlatformIO

A **toolchain** is everything between your source code and a running chip: the editor, the compiler for your chip's CPU, the libraries, the uploader and the serial monitor. The Arduino ecosystem bundles all of that into something friendly, and it runs on far more than Arduino boards: ESP32, Pico and hundreds of others plug in as **cores**.

#### Arduino IDE 2

The **Arduino IDE 2** (the 2.3.x series in 2026) is a real code editor with autocompletion, a serial monitor and plotter, a library manager and a debugger for supported boards. To add ESP32 support:

1. **File > Preferences > Additional boards manager URLs:** add `https://espressif.github.io/arduino-esp32/package_esp32_index.json`.
2. **Tools > Board > Boards Manager:** search "esp32" and install **esp32 by Espressif Systems**.
3. Pick your board (for a generic module, "ESP32 Dev Module" or "ESP32C6 Dev Module") and its port, then upload.

An Arduino **sketch** has two functions: `setup()` runs once, `loop()` runs forever. Underneath, the ESP32 core runs FreeRTOS and calls `loop()` from a task, but you don't need to know that to start.

> [!NOTE]
> **Core versions matter on ESP32.** Espressif's Arduino core moved to version 3.x in 2024 (built on ESP-IDF 5) with API changes such as the new LEDC (PWM) and timer functions, and released **4.0.0** in November 2026 on ESP-IDF 6.1, with the 3.3.x line kept for maintenance. The sketches in this guide were compiled against core 4.0.0 and use APIs that also exist in 3.x. Tutorials written for core 2.x often use `ledcSetup()` and `timerBegin(0, 80, true)`, which no longer compile: look for the 3.x-style calls shown here.

#### arduino-cli: the same thing, scriptable

**arduino-cli** does everything the IDE does from a terminal, which is great for build scripts, CI and remote machines. On macOS, `brew install arduino-cli`; Linux and Windows have install scripts and binaries on the Arduino website.

```bash
arduino-cli config init
arduino-cli config add board_manager.additional_urls \
  https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core update-index
arduino-cli core install esp32:esp32
arduino-cli lib install PubSubClient "Adafruit BME280 Library"

arduino-cli board list                                  # find the port
arduino-cli compile -b esp32:esp32:esp32 code/arduino/blink_button
arduino-cli upload  -b esp32:esp32:esp32 -p /dev/ttyUSB0 code/arduino/blink_button
arduino-cli monitor -p /dev/ttyUSB0 -c baudrate=115200
```

The `-b` (FQBN, fully qualified board name) is `vendor:architecture:board`, with options after a colon, e.g. `esp32:esp32:esp32c6:ZigbeeMode=ed,PartitionScheme=zigbee` for the Zigbee sketch in Section 28. `arduino-cli board details -b <fqbn>` lists every option.

#### PlatformIO: the power-user option

**PlatformIO** is a build system and package manager that lives inside VS Code (or runs as the `pio` command). It pins exact versions of the platform and libraries per project in a `platformio.ini`, supports unit tests, and handles many boards per project. It's what many professionals and serious hobbyists use for anything bigger than a sketch.

One wrinkle worth knowing: PlatformIO's official `espressif32` platform stayed on the older Arduino 2.x core, and the community **pioarduino** fork carries newer cores. To use the current Arduino-ESP32 core in PlatformIO:

```ini
; platformio.ini
[env:climate]
platform = https://github.com/pioarduino/platform-espressif32/releases/download/stable/platform-espressif32.zip
board = esp32dev
framework = arduino
monitor_speed = 115200
lib_deps =
    knolleary/PubSubClient
    adafruit/Adafruit BME280 Library
```

```bash
pio run                 # build
pio run -t upload       # flash
pio device monitor      # serial monitor
```

Which to use? **Arduino IDE** to learn and for quick sketches, **arduino-cli** to script it, **PlatformIO** when a project has several files, several boards or several people. They all compile the same Arduino code.

> **Try It Yourself (10 mins):** Install arduino-cli and the ESP32 core, then compile `code/arduino/blink_button` from this guide's repo for `esp32:esp32:esp32`. Note the "Sketch uses N bytes" line. Then compile the same sketch for `esp32:esp32:esp32c3` and compare sizes.

### 13. ESP-IDF and MicroPython

Arduino isn't the only way in. Two other toolchains matter for the ESP32 and the Pico, at opposite ends of a spectrum.

#### ESP-IDF: the full-power native framework

**ESP-IDF** (Espressif IoT Development Framework) is Espressif's own C framework, built on FreeRTOS. The Arduino core is actually a layer on top of it. ESP-IDF gives you every feature first (new chips, Zigbee and Thread stacks, secure boot, the latest power management), a configuration menu (`menuconfig`), and a production-grade build system based on CMake. Version 6.0 arrived in March 2026 with a new installation manager, and 6.1 followed.

The workflow, once installed:

```bash
idf.py create-project hello && cd hello
idf.py set-target esp32c6        # pick the chip
idf.py menuconfig                # optional: tweak settings
idf.py build
idf.py -p /dev/ttyUSB0 flash monitor   # Ctrl+] exits the monitor
```

When to graduate to ESP-IDF: you need a feature the Arduino core doesn't expose, you're building a product (secure boot, flash encryption, factory provisioning), or you want full control of tasks and memory. Many people prototype in Arduino and port the parts that matter. The ESP-IDF examples folder is one of the best learning resources in embedded.

#### MicroPython: Python on the chip

**MicroPython** is a lean implementation of Python 3 that runs directly on microcontrollers: ESP32 variants, the Raspberry Pi Pico and Pico 2, many STM32 boards and more. Version 1.28 was the latest stable release when this guide was checked. You flash a firmware file once, then upload `.py` files and run them, or type at a live **REPL** (read-eval-print loop) over USB.

For a Pico 2 or Pico 2 W: download the `.uf2` from micropython.org, hold **BOOTSEL** while plugging in, and drag the file onto the drive that appears. For an ESP32, download the `.bin` and flash it with **esptool**:

```bash
uv tool install esptool
uv tool install mpremote
esptool --port /dev/ttyUSB0 erase-flash
esptool --port /dev/ttyUSB0 write-flash 0x1000 ESP32_GENERIC-<version>.bin   # classic ESP32 offset
mpremote connect list
mpremote repl                       # Ctrl+] exits
mpremote cp main.py :main.py        # main.py runs at every boot
mpremote mip install umqtt.simple   # install a library from micropython-lib
```

(The flash offset differs by chip: 0x1000 for the classic ESP32, 0x0 for the S3, C3 and C6. The download page says which.)

The REPL is MicroPython's superpower: type `from machine import Pin; Pin(2, Pin.OUT).on()` and the LED lights instantly, no compile. **Thonny** is a beginner-friendly editor with a MicroPython mode if you prefer a GUI.

The tradeoffs: MicroPython is roughly 10–100× slower than C for tight loops and uses more RAM, and you get fewer libraries for exotic hardware. For sensors, MQTT and logic that runs every few seconds, none of that matters, and it's a joy to write. The repo's `code/micropython/climate_node.py` is a complete Wi-Fi + MQTT + deep sleep node in about 60 lines.

> [!TIP]
> **CircuitPython** is Adafruit's friendly fork of MicroPython, with a huge driver library and a "board shows up as a USB drive, edit `code.py`" workflow. If you buy Adafruit hardware, try it.

> **Try It Yourself (10 mins):** Flash MicroPython onto an ESP32 or Pico, open the REPL, and blink the LED by hand: create the `Pin`, call `.on()` and `.off()`, then write a three-line `for` loop with `time.sleep(0.5)`. Notice that you never compiled anything.

### 14. Raspberry Pi OS, Python, gpiozero and lgpio

The Raspberry Pi is a Linux computer, so programming it is "normal" programming with a GPIO header bolted on. That's a strength (any language, any library, SSH, Git, Docker) and a responsibility (it needs updates, backups and proper shutdowns).

#### Setting up

Use **Raspberry Pi Imager** to write **Raspberry Pi OS** to a microSD card or SSD. The current release is based on Debian 13 "Trixie" (released in October 2025). For a gateway, pick **Raspberry Pi OS Lite** (no desktop) and, in Imager's customization screen, set a hostname, a user with a strong password (there is no default `pi` user any more), your Wi-Fi, and **enable SSH with a public key**. Then:

```bash
ssh sam@greenhouse-pi.local
sudo apt update && sudo apt full-upgrade -y
sudo raspi-config            # Interface Options: enable I2C, SPI, Serial Port as needed
```

The Pro Enough New User's Guide to Linux covers SSH, `apt`, users and permissions; the Pro Enough Guide to System Administration covers keeping a server healthy.

#### Python environments

Modern Raspberry Pi OS (like Debian and Ubuntu) blocks `pip install` into the system Python to protect the OS's own packages. Use a **virtual environment** per project. The `--system-site-packages` flag lets the venv see the GPIO libraries that come preinstalled:

```bash
python3 -m venv --system-site-packages ~/greenhouse/.venv
source ~/greenhouse/.venv/bin/activate
pip install paho-mqtt pyserial
```

#### The 40-pin header

The Pi's header gives you 3.3 V and 5 V power pins, grounds, and about 26 GPIO pins, several of which double as I2C (GPIO 2/3), SPI (GPIO 7–11), and UART (GPIO 14/15). **All GPIO is 3.3 V and not 5 V tolerant.** The 5 V pins come straight from the power supply: great for powering a module, deadly for a GPIO input. Run `pinout` on the Pi for a diagram of your exact model. Note that the GPIO numbers (BCM numbering, used by all the libraries here) are not the physical pin numbers.

#### gpiozero and lgpio

**gpiozero** is the friendly, official-docs-recommended Python GPIO library, preinstalled on Raspberry Pi OS. It thinks in devices (`LED`, `Button`, `PWMLED`, `MotionSensor`, `DistanceSensor`) instead of registers. Under the hood it uses a **pin factory**; on the Pi 5 the default is **lgpio**, which talks to the kernel's GPIO character device. (The Pi 5 moved GPIO to its RP1 I/O chip, so old libraries that poked memory directly, like the original RPi.GPIO, don't work there; Raspberry Pi OS ships `rpi-lgpio` as a compatible drop-in for old scripts.)

```python
#!/usr/bin/env python3
"""LED on GPIO17 (with a 270 ohm resistor), button between GPIO27 and GND."""
from signal import pause

from gpiozero import LED, Button

led = LED(17)
button = Button(27, pull_up=True, bounce_time=0.03)   # internal pull-up, 30 ms debounce

button.when_pressed = led.toggle
print("Press the button (Ctrl+C to quit)")
pause()
```

That's `code/pi/button_led.py`. Notice what gpiozero hides: the pull-up, the debounce and the edge detection all happen in one line.

For lower-level work, **lgpio** gives you direct pin, PWM, I2C, SPI and serial calls, and the command-line tools from **libgpiod** (`gpiodetect`, `gpioinfo`, `gpioget`, `gpioset`) let you poke pins from the shell. For I2C sensors, `sudo apt install i2c-tools` gives you `i2cdetect -y 1`, the Pi's version of the I2C scanner in Section 17.

> [!CAUTION]
> **Don't pull the plug.** A Pi writing to its SD card when power vanishes can corrupt the file system. Shut down with `sudo poweroff`, use the official power supply (the Pi 5 wants a 5 V, 5 A USB-C supply to run USB peripherals at full power), and for a gateway consider an SSD, a small UPS HAT, or a read-only root file system (Section 31).

> **Try It Yourself (10 mins):** On a Pi, wire the LED and button, run `button_led.py`, then change it so the LED blinks (`led.blink()`) while the button is held and stops when released (`button.when_released`). Run `pinout` first to find the pins.

### 15. GPIO, Interrupts and Timers

Now the core skill of embedded programming: doing several things at once on a chip that, at heart, does one thing at a time.

#### The problem with delay()

The first Arduino sketch everyone writes blinks an LED with `delay(500)`. It works, but during that half second the chip does *nothing*: it misses button presses, serial bytes and sensor deadlines. Real firmware almost never calls `delay()` in its main loop. Instead, it checks the time and acts when enough has passed:

```cpp
unsigned long lastBlink = 0;
const unsigned long BLINK_MS = 500;

void loop() {
  unsigned long now = millis();
  if (now - lastBlink >= BLINK_MS) {   // subtraction survives millis() rollover
    lastBlink = now;
    ledOn = !ledOn;
    digitalWrite(LED_PIN, ledOn);
  }
  // ...check buttons, read serial, update sensors: nothing here ever waits
}
```

This **non-blocking** pattern scales: each job keeps its own "last time" and the loop spins thousands of times a second, servicing each one when it's due. The full version with debouncing is `code/arduino/blink_button/blink_button.ino`. The `now - last >= interval` form matters: `millis()` wraps around to zero after about 49.7 days, and unsigned subtraction handles that correctly, while `now >= last + interval` breaks.

#### Interrupts

Sometimes polling isn't fast enough: a pulse from a flow meter or a rain gauge may be over before the loop comes around. An **interrupt** makes the hardware stop the main program, run a small function (an **ISR**, interrupt service routine) and return.

```cpp
volatile unsigned long pulses = 0;       // volatile: changed behind the compiler's back

void IRAM_ATTR onPulse() { pulses++; }   // ESP32: keep ISRs in RAM with IRAM_ATTR

void setup() {
  pinMode(FLOW_PIN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(FLOW_PIN), onPulse, FALLING);
}
```

ISR rules every embedded engineer learns the hard way:

1. **Keep it tiny.** Set a flag, increment a counter, store a timestamp. No `Serial.print`, no `delay`, no Wi-Fi, no memory allocation.
2. **Mark shared variables `volatile`** so the compiler re-reads them every time.
3. **Read multi-byte shared values with interrupts briefly disabled** (`noInterrupts()` / `interrupts()`), or the ISR could change half of a 32-bit value while you're reading it. On an 8-bit AVR this bites constantly; on a 32-bit ESP32, reading an aligned 32-bit value is atomic, but the habit is still good.
4. **Bouncy inputs make many interrupts.** A mechanical switch on an interrupt pin can fire dozens of times per press (the blink_button sketch prints both counts so you can watch it happen).

#### Hardware timers

A **timer** is a counter driven by a clock. It can fire an interrupt at an exact rate, independent of what your loop is doing: sample an ADC at exactly 1 kHz, generate a precise pulse, time an echo. In the ESP32 Arduino core 3.x and 4.x:

```cpp
hw_timer_t *timer = nullptr;
volatile uint32_t ticks = 0;
void IRAM_ATTR onTimer() { ticks++; }

void setup() {
  timer = timerBegin(1000000);           // timer clock 1 MHz: one tick = 1 us
  timerAttachInterrupt(timer, &onTimer);
  timerAlarm(timer, 1000, true, 0);      // every 1000 ticks (1 ms), auto-reload, forever
}
```

#### When you need an RTOS

On the ESP32 you're already running **FreeRTOS**, a small real-time operating system, and you can create your own **tasks** with `xTaskCreate()`: one task reads sensors, another handles MQTT, each with its own loop and priority. That's cleaner than one giant loop once a project has several independent jobs, but it brings new problems (shared data needs queues or mutexes). Start with the non-blocking loop; reach for tasks when the loop gets tangled. Zephyr is the other big open-source RTOS, increasingly common in industry.

> **Try It Yourself (10 mins):** Flash `blink_button.ino`, open the serial monitor and press the button ten times. Compare "press #" with "raw falling edges seen by ISR." The gap is your switch's bounce. Then change `DEBOUNCE_MS` to 1 and watch extra presses appear.

### 16. ADC and PWM

The world is analog; your chip is digital. The **ADC** (analog-to-digital converter) brings voltages in, and **PWM** (pulse-width modulation) fakes analog voltages going out.

#### The ADC

An ADC measures a voltage and returns an integer from $0$ to $2^n - 1$. An $n$-bit ADC divides its range into $2^n$ steps of size $1\ \text{LSB} = V_{\text{ref}} / 2^n$:

$$
\text{reading} = \left\lfloor \frac{V_{\text{in}}}{V_{\text{ref}}} \times 2^n \right\rfloor \quad (\text{clamped to } 2^n - 1)
$$

A 12-bit ADC (ESP32, Pico) over 3.3 V has steps (one **LSB**, least significant bit) of about 0.8 mV. A 10-bit Arduino UNO R3 over 5 V: about 4.9 mV.

Real ADCs are less perfect than the bit count suggests:

- **The ESP32's ADC is noisy and somewhat nonlinear**, especially near the ends of its range. Use `analogReadMilliVolts()`, which applies the chip's factory calibration, average several readings, and stay away from the top and bottom ~100 mV.
- **On the classic ESP32, ADC2 pins don't work while Wi-Fi is on.** Use ADC1 pins (GPIO 32–39) for anything that must read while connected.
- **Source impedance matters.** The ADC briefly charges a small internal capacitor when it samples. A high-resistance source (like a 1 MΩ divider) can't charge it in time and reads low. Keep divider resistance moderate, or add a 100 nF capacitor from the ADC pin to ground as a local reservoir.
- **Never exceed the pin's voltage.** To measure a 4.2 V lithium cell, divide it first (Section 6): 100 kΩ over 100 kΩ gives 2.1 V, drawing only about 21 µA from the battery.

For precise measurements (load cells, thermocouples, energy meters), use an external ADC chip over I2C or SPI, such as the ADS1115 (16-bit) or HX711 (24-bit, for load cells).

#### PWM

A digital pin can only be fully on or off, but if you switch it fast enough, the *average* is anywhere in between. **Duty cycle** is the fraction of time it's on.

![Three square waves with the same period: 25 percent duty cycle (high a quarter of the time), 50 percent and 75 percent. A dashed line on each shows the average voltage, 0.83 V, 1.65 V and 2.48 V for a 3.3 V signal.](figures/fig_pwm.svg)

*Figure 7. PWM: the same frequency, three duty cycles. An LED, a motor or a low-pass filter sees the average.*

Uses: dimming LEDs (the eye averages anything above ~200 Hz; use a few kHz to avoid flicker on camera), controlling DC motor speed through a MOSFET, driving piezo buzzers, and **servos**, which read the *width* of a pulse repeated at 50 Hz (about 1.0–2.0 ms for full left to full right; check the servo's datasheet).

On the ESP32, the LEDC peripheral generates PWM on almost any pin. In core 3.x and 4.x:

```cpp
const int LED_PIN = 2;
ledcAttach(LED_PIN, 5000, 10);   // 5 kHz, 10-bit resolution (0..1023)
ledcWrite(LED_PIN, 512);         // 50% duty
```

Frequency and resolution trade off: the timer's clock divided by the PWM frequency limits how many steps you get. At an 80 MHz clock and 25 kHz (a common silent motor and fan frequency), you get at most 11 bits. The repo's `code/esp32/adc_pwm/adc_pwm.ino` reads a potentiometer and sets an LED's brightness, putting both halves together.

> **Try It Yourself (10 mins):** (a) What is one LSB of a 10-bit ADC with a 5 V reference? (b) You want to monitor a 12 V lead-acid battery (up to 14.4 V when charging) with an ESP32's ADC: choose a divider that keeps the pin under about 3 V, and compute the current it draws. Answers in Appendix D.

### 17. UART, I2C and SPI (and When to Grab a Logic Analyzer)

Almost every sensor, display, radio and memory chip talks to your MCU through one of three serial buses. Knowing all three, and when each fits, covers 90% of hardware integration.

| | UART | I2C | SPI |
| :--- | :--- | :--- | :--- |
| Wires | TX, RX (+GND) | SDA, SCL (+GND) | SCK, MOSI (COPI), MISO (CIPO), CS per device (+GND) |
| Devices | 2 (point to point) | Up to ~100+ on one bus (7-bit addresses) | Several, one chip-select each |
| Clock | None: both sides agree on baud rate | Shared, from the controller | Shared, from the controller |
| Typical speed | 9600 to 921,600 baud | 100 kHz, 400 kHz, 1 MHz | 1 to 80 MHz |
| Good for | GPS, modems, debug console, RS-485 | Sensors, small displays, EEPROMs | Displays, SD cards, fast ADCs, radios |

#### UART

A **UART** (universal asynchronous receiver-transmitter) sends bytes one bit at a time with no clock wire. Both sides agree in advance on the **baud rate** (bits per second) and format, almost always **8N1**: 8 data bits, no parity, 1 stop bit. The line idles high; a **start bit** (low) says "byte coming," then the data bits go out least significant first, then a **stop bit** (high).

![Timing diagram of the UART frame for the letter A, 0x41, at 8N1: idle high, a low start bit, data bits 1,0,0,0,0,0,1,0 sent least significant bit first, a high stop bit, then idle. Each bit lasts 8.68 microseconds at 115,200 baud.](figures/fig_uart_frame.svg)

*Figure 8. One UART byte ("A" = 0x41) at 115,200 baud 8N1: ten bit-times, about 87 µs.*

Two rules: **TX goes to RX** (cross them over), and both sides must share **ground** and **voltage level**. A "serial" port on an old PC or industrial gear may be **RS-232**, which uses ±3 to ±15 V: it will destroy a 3.3 V pin without a converter chip (MAX3232-class). RS-485, in Section 19, is UART bytes on a sturdier physical layer.

#### I2C

**I2C** (inter-integrated circuit, often written I²C) uses two open-drain wires: **SDA** (data) and **SCL** (clock), each pulled up by a resistor (Section 7). The controller starts every transaction by sending a 7-bit **address**; the device with that address answers with an **ACK** (pulling SDA low for one clock). Then it reads or writes registers.

Pull-up values matter more than tutorials admit. Too large and the lines rise too slowly (the bus capacitance charges through the resistor); too small and devices can't pull the line low. The NXP I2C specification gives the bounds; for a 3.3 V bus at 400 kHz with modest wiring, 2.2–4.7 kΩ is typical.

![Left: an I2C bus with a controller and two sensors on shared SDA and SCL lines, each line pulled up to 3.3 V by one resistor. Right: rising edges of SCL for pull-ups of 1 kilohm, 4.7 kilohm and 10 kilohm with 200 picofarads of bus capacitance, showing 10 kilohm rising too slowly for 400 kHz.](figures/fig_i2c_pullups.svg)

*Figure 9. I2C wiring and why pull-up size matters: the 10 kΩ edge is too lazy for a 400 kHz clock on a 200 pF bus.*

Common I2C gotchas: two modules each with their own pull-ups (in parallel, they can end up too strong: remove some), two devices with the same address (many sensors have an address-select pin), long wires (I2C was designed for inside one board: beyond about a meter, use a bus extender or a different bus), and devices that need a few milliseconds after power-up before they answer.

The **I2C scanner** is the first thing to run when a sensor doesn't respond. It tries every address and reports which ones ACK:

```cpp
for (uint8_t addr = 0x08; addr <= 0x77; addr++) {
  Wire.beginTransmission(addr);
  if (Wire.endTransmission() == 0) { Serial.print("found 0x"); Serial.println(addr, HEX); }
}
```

The full version is `code/arduino/i2c_scanner/i2c_scanner.ino`; on a Pi, `i2cdetect -y 1` does the same.

#### SPI

**SPI** (serial peripheral interface) uses a clock, a data line each way (the newer names are **COPI**, controller out peripheral in, and **CIPO**, controller in peripheral out; older docs say MOSI and MISO) and one **chip select** (CS) per device. Pull CS low, clock bytes in and out at the same time, raise CS. No addresses, no ACKs, and it's fast: tens of MHz. Its gotchas: four **modes** (combinations of clock polarity and phase, CPOL/CPHA) that must match the device's datasheet, and keeping wires short at high speed.

#### Logic analyzer time

When a bus doesn't work, stop guessing and look. Clip a logic analyzer onto the lines (and ground!), capture, and add a **protocol decoder** in PulseView (UART, I2C, SPI, CAN and Modbus decoders are built in). In seconds you'll see whether the address goes out, whether anyone ACKs, whether the baud rate is right, or whether CS ever goes low. Rule of thumb: sample at least 4–10 times faster than the signal, so a 24 MHz analyzer is fine for I2C and UART and for SPI up to a few MHz.

> **Try It Yourself (10 mins):** (a) How long does one byte take at 115,200 baud 8N1? (b) A 3.3 V I2C bus at 400 kHz has about 100 pF of capacitance; using the rise-time rule $t_r \approx 0.85 \, R C$ and a 300 ns limit, what's the largest pull-up you can use? Check with `code/pi/calcs.py` and Appendix D.

### 18. ESP32 Networking: Wi-Fi, BLE, MQTT, Deep Sleep and OTA

The ESP32's reason to exist is connectivity. This section covers the five building blocks of a connected node; Section 26 assembles them into the greenhouse climate node.

#### Wi-Fi

Joining a network takes a few lines (`WiFi.begin(ssid, password)` and wait for `WL_CONNECTED`), but robust code adds a **timeout** and a plan for failure: if Wi-Fi isn't back in 10 seconds, give up, sleep, and try later, rather than spinning forever with the radio on. Most ESP32s speak 2.4 GHz only (the ESP32-C5 adds 5 GHz). Give IoT devices their own SSID or VLAN where you can, so a compromised gadget can't reach your laptop (the Pro Enough Guide to IP Networking explains VLANs and Wi-Fi in depth).

#### Bluetooth Low Energy

**BLE** suits short-range links to phones: setup and provisioning, wearables, beacons. Its model is a **server** with **services** containing **characteristics** (values you read, write or subscribe to). For the greenhouse we use Wi-Fi and Zigbee, but BLE is a fine way to give a node its Wi-Fi credentials without hard-coding them (Espressif's provisioning libraries do exactly this).

#### MQTT: the IoT message bus

**MQTT** is a lightweight publish/subscribe protocol that runs over TCP. Devices don't talk to each other directly; they talk to a **broker** (Mosquitto, in Part 5). Publishers send messages to **topics** (`greenhouse/climate-1/climate`); subscribers ask for topics, with wildcards (`+` for one level, `#` for everything below).

```mermaid
sequenceDiagram
    participant N as ESP32 node
    participant B as Broker (Mosquitto on the Pi)
    participant D as Dashboard and alerts
    D->>B: SUBSCRIBE greenhouse/#35;
    N->>B: CONNECT (client id, user, password, last will)
    N->>B: PUBLISH greenhouse/climate-1/climate {"t":24.1}
    B->>D: greenhouse/climate-1/climate {"t":24.1}
    N--xB: (node vanishes without DISCONNECT)
    B->>D: greenhouse/climate-1/status "offline" (last will)
```

*Figure 10. MQTT publish/subscribe. The broker decouples senders from receivers, and the "last will" tells everyone when a node drops off.*

Features worth using from day one:

- **QoS** (quality of service): 0 = at most once (fire and forget), 1 = at least once (acknowledged, may duplicate), 2 = exactly once (slowest). Sensor readings: 0 or 1. Commands: 1.
- **Retained messages:** the broker keeps the last message on a topic and hands it to new subscribers immediately. Good for status and configuration.
- **Last will and testament (LWT):** a message the broker publishes for a client that disappears without saying goodbye.
- **Topic design:** `site/device/kind`, lowercase, no spaces. Put data in JSON payloads.
- **MQTT 5** adds features like message expiry and user properties; MQTT 3.1.1 is still what most small client libraries speak, and either works here.

#### Deep sleep

An ESP32 with Wi-Fi on draws around 100 mA or more, with transmit peaks of several hundred. In **deep sleep**, the CPUs and radio are off and only the RTC (real-time clock) domain runs: the chip itself draws on the order of 10 µA. (Whole dev boards often draw far more in sleep, because of their USB bridge, regulator and power LED; battery nodes use bare modules or low-power boards.) Waking from deep sleep is a reset: `setup()` runs again, and only variables marked `RTC_DATA_ATTR` survive.

![Plot of current against time for a node that wakes every 5 minutes: brief 2-second spikes to about 80 milliamps, with Wi-Fi transmit peaks, separated by long flat stretches at about 15 microamps. A second panel shows battery life in days against wake interval for a 2000 mAh cell.](figures/fig_sleep_current.svg)

*Figure 11. Why deep sleep matters: average current is dominated by how often and how long you're awake.*

The math is a weighted average. Awake 2 s at 80 mA every 5 minutes, asleep at 15 µA otherwise:

$$
I_{\text{avg}} = \frac{80 \times 2 + 0.015 \times 298}{300} \approx 0.55\ \text{mA}
$$

A 2,000 mAh cell would last about 150 days in an ideal world. Wake every minute instead and it drops to about a month. Shortening the awake time (static IP instead of DHCP, a fast-reconnect to a known access point, publishing and going straight back to sleep) is usually the biggest win.

#### OTA updates

Once a node is screwed to a greenhouse post, you don't want to climb a ladder with a USB cable. **OTA** (over-the-air) updates download new firmware over the network into a spare flash partition, verify it, and reboot into it; if the new image fails to boot, the bootloader can roll back. Two common styles:

- **Push:** the node runs an OTA server (ArduinoOTA) and you upload from the IDE. Easy on a bench, useless for a node that's asleep 99% of the time.
- **Pull:** the node checks for an update when it wakes (here, via a retained MQTT message with a version and URL) and downloads it over HTTP(S) with `httpUpdate`. That's what `climate_node.ino` does.

For real deployments, download over **HTTPS** and enable **signed images** (Espressif's secure boot verifies the firmware's signature before running it), so nobody on the network can push you a malicious build. Section 32 covers that.

> [!TIP]
> **Plan for the bad update.** Keep the old firmware's partition until the new one has connected and reported in, and keep one node on your bench running the same build so you can test before rolling out.

> **Try It Yourself (5 mins):** Using the formula above, compute the average current and battery life for a node that's awake for 1.2 s at 90 mA every 10 minutes and sleeps at 25 µA, on a 2,600 mAh cell. Which change helps more: halving the awake time or halving the sleep current? Answers in Appendix D.

## Part 4: Field Buses: RS-485, Modbus, Zigbee and CAN

### 19. RS-485: Differential Signalling, Termination and Biasing

UART is great across a desk. Across a greenhouse, a barn or a factory floor, it falls apart: long wires pick up noise from pumps and lights, and grounds at two ends of a building can sit volts apart. **RS-485** (formally TIA-485-A) fixes that with one clever idea, and it has been the backbone of industrial sensors for decades.

#### The idea: send the difference

Instead of one wire measured against ground, RS-485 uses a **twisted pair**, A and B, driven in opposite directions. The receiver looks only at the **difference** $V_A - V_B$. Noise that couples into the pair hits both wires almost equally (that's what the twisting is for), so it cancels out in the subtraction. A receiver needs only about ±200 mV of difference to decide a bit, while drivers produce at least 1.5 V across a loaded bus, so there's plenty of margin. The standard also tolerates a wide **common-mode** range (roughly −7 V to +12 V), which absorbs ground differences between distant devices.

The result: up to about 1,200 m (4,000 ft) of cable at lower data rates (around 100 kbit/s), shorter at higher rates, and up to 32 "unit loads" on one bus (many modern transceivers are 1/4 or 1/8 unit load, allowing more devices).

#### Half-duplex: taking turns

Most field installations use **2-wire half-duplex** RS-485: everyone shares one pair, and only one device talks at a time. Each node has a **transceiver** chip (MAX485 for 5 V, MAX3485 or SP3485 for 3.3 V, and many newer equivalents) with four logic pins:

- **DI** (driver in) from your UART TX, and **RO** (receiver out) to your UART RX.
- **DE** (driver enable, active high) and **/RE** (receiver enable, active low). Tie them together to one GPIO: high to talk, low to listen.

The critical timing: turn DE on *before* the first bit and off *after* the last stop bit has fully left. Turn it off too early and you chop the end of your message; too late and you talk over the reply. In Arduino code, `Serial2.flush()` waits until transmission is complete, then you drop DE. (Some modules auto-switch direction, and the ESP32's UART can drive RTS as a DE signal in RS-485 mode; both are fine once you understand the manual version.)

#### Termination and biasing

![An RS-485 bus: a twisted pair running left to right with a 120 ohm terminator at each end. Three nodes tap the bus with short stubs: an ESP32 controller, a soil sensor and an energy meter. At the controller end, a 560 ohm pull-up on A to 5 V and a 560 ohm pull-down on B to ground set the idle state. A separate ground reference wire runs alongside.](figures/fig_rs485_bus.svg)

*Figure 12. A correct RS-485 bus: one daisy-chained cable, 120 Ω at both ends, biasing at one place, short stubs, and a ground reference conductor.*

- **Termination:** at high speeds and long lengths, a signal reaching the end of a cable reflects back and corrupts later bits, like an echo. A **120 Ω resistor across A and B at each physical end** (matching the cable's characteristic impedance) absorbs it. Exactly two, at the ends, not at every node. Measured across A and B with everything powered off, a correctly terminated bus reads about 60 Ω (two 120 Ω in parallel).
- **Biasing (fail-safe):** when nobody is driving, the bus floats, and receivers may see random bits in the noise. A **pull-up on A and a pull-down on B** (at one place on the bus, usually the controller—typically 560–680 Ω from a 5 V rail, or ~390 Ω from 3.3 V) hold the idle difference across a 60 Ω terminated bus above the 200 mV threshold, so idle reads as a clean "1." (Many newer transceivers build fail-safe thresholds into the receiver so external bias resistors are optional.) Many modules include biasing and termination resistors, sometimes with jumpers. Check, because three modules each adding their own termination give you 40 Ω and a weak signal.
- **Topology:** daisy-chain the cable from device to device. Avoid stars and long branches (stubs); keep any stub to a few tens of centimeters at most.
- **Ground:** run a third conductor (or the cable shield's drain, per the installation guidelines) as a ground reference between nodes so the common-mode voltage stays in range. "RS-485 is two wires" is a myth that causes real failures.

> [!CAUTION]
> **A/B naming is a mess.** The standard calls the inverting line A and the non-inverting line B, but many manufacturers label them the other way, or use D+/D−. If a correctly wired bus is silent, swapping A and B at one device is a legitimate first test, not a hack (Section 33).

#### Isolation

For buses that run between buildings or near big motors, **isolated** transceivers (with a built-in galvanic barrier and an isolated power supply) protect your MCU from ground loops and surges. Add surge protection (TVS diodes) at the cable entry point for anything outdoors.

> **Try It Yourself (5 mins):** (a) What resistance should you measure between A and B on a powered-off, correctly terminated bus? What would you measure with a third terminator by mistake? (b) A 5 V bias network uses 680 Ω pull-up and pull-down with a 60 Ω terminated bus between them: roughly what idle differential voltage results, and is it above 200 mV? Answers in Appendix D.

### 20. Modbus RTU: Frames, Function Codes and CRC

RS-485 moves bits. **Modbus** gives them meaning. Created by Modicon in 1979 for its PLCs, it's simple, open and still everywhere: energy meters, soil probes, VFDs, solar inverters, HVAC controllers. **Modbus RTU** is its compact binary form on serial lines (RS-485, sometimes RS-232). Modbus TCP carries the same messages over Ethernet.

#### The model

One **client** (traditionally called the master) asks; **servers** (slaves) answer. Servers never speak unless asked. Each server has an address from 1 to 247 (0 is broadcast: everyone obeys, nobody answers). Data lives in four tables:

| Table | Size | Access | Read with | Write with |
| :--- | :--- | :--- | :--- | :--- |
| Coils | 1 bit | Read/write | 0x01 | 0x05 (one), 0x0F (many) |
| Discrete inputs | 1 bit | Read-only | 0x02 | n/a |
| Input registers | 16 bits | Read-only | 0x04 | n/a |
| Holding registers | 16 bits | Read/write | 0x03 | 0x06 (one), 0x10 (many) |

A device's manual has a **register map**: "register 0x0000: soil moisture, unit 0.1 %; register 0x0001: temperature, signed, unit 0.1 °C." Values bigger than 16 bits (32-bit floats, energy totals) span two registers, and the word order varies by vendor: test it.

> [!NOTE]
> **The off-by-one trap.** Many manuals use "40001-style" numbering (holding register 1 = 40001), while the protocol itself uses zero-based addresses. "Register 40001" is protocol address 0x0000. If you read sensible-looking but wrong values, try the address one lower or one higher.

#### The frame

An RTU frame is: **address** (1 byte), **function code** (1 byte), **data** (n bytes), **CRC** (2 bytes, low byte first). Frames are separated by at least **3.5 character times** of silence; that gap is how receivers know a new frame has started. One RTU character is 11 bits (start, 8 data, parity or a second stop bit, stop), so at 9600 baud a character is about 1.15 ms and the gap about 4 ms. (Above 19,200 baud the spec fixes the gap at 1.75 ms.) The specification's default format is 8 data bits with even parity, but many low-cost devices ship at 8N1, typically 4800 or 9600 baud: the device's manual wins.

Reading three holding registers from device 1, starting at 0:

```mermaid
sequenceDiagram
    participant C as Client (ESP32)
    participant S as Server 1 (soil probe)
    C->>S: 01 03 00 00 00 03 05 CB
    Note right of C: addr, fn 03, start 0x0000, count 3, CRC
    S->>C: 01 03 06 01 3A 00 E1 01 9C A9 6E
    Note left of S: addr, fn 03, 6 bytes: 314, 225, 412, CRC
```

*Figure 13. A Modbus RTU exchange. 0x013A = 314 (31.4 % moisture), 0x00E1 = 225 (22.5 °C), 0x019C = 412 µS/cm.*

If the server can't do what you asked, it returns an **exception**: the function code with its top bit set (0x83 for a failed 0x03) and an exception code: 01 illegal function, 02 illegal data address, 03 illegal data value, 04 server device failure. An exception is good news in a way: the wiring works.

#### The CRC

The **CRC-16** (cyclic redundancy check) is a checksum that catches virtually all the errors noise produces. Modbus uses initial value 0xFFFF and the reflected polynomial 0xA001. It's eight lines in any language:

```python
def crc16_modbus(data: bytes) -> int:
    """CRC-16/MODBUS: reflected polynomial 0xA001, initial value 0xFFFF."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc
```

Running `python3 code/pi/modbus_rtu.py` builds the request above, decodes the reply, and shows what a single flipped bit does:

```text
request : 01 03 00 00 00 03 05 cb
reply   : 01 03 06 01 3a 00 e1 01 9c a9 6e
decoded : moisture 31.4 %, temp 22.5 C, EC 412 uS/cm
 9600 baud: char 1.146 ms, 3.5-char gap 4.01 ms
19200 baud: char 0.573 ms, 3.5-char gap 2.01 ms
1 flipped bit -> CRC mismatch (noise, termination, baud rate?)
```

The ESP32 version, with DE/RE direction control, timeouts and exception handling, is `code/esp32/modbus_soil/modbus_soil.ino`. In production code you can also use a library (e.g. **pymodbus** on the Pi, or one of several Arduino Modbus libraries), but writing one exchange by hand once makes every library's error messages make sense.

> [!TIP]
> **Test from the Pi first.** A USB-RS485 adapter plus the Python script (or a GUI Modbus tool) lets you prove the sensor's address, baud rate and register map before you write any firmware. Then the ESP32 only has to do what already worked.

> **Try It Yourself (10 mins):** Change `demo()` in `modbus_rtu.py` to build a request that reads 2 **input** registers (function 0x04) starting at address 0x0010 from device 7. Print it in hex. Then work out by hand: how many milliseconds does the request plus a 2-register reply take on the wire at 9600 baud, ignoring gaps? Answers in Appendix D.

### 21. Zigbee: 802.15.4 Mesh, Zigbee 3.0, and Where Thread and Matter Fit

Wi-Fi is great for a node with a power supply. For a coin-cell door sensor that should run for two years, Wi-Fi's power appetite is a dealbreaker. **Zigbee** was built for exactly that: low data rates, very low power, and a **mesh** network that grows stronger as you add devices.

#### The layers

- **IEEE 802.15.4** is the radio: in the 2.4 GHz band, 16 channels (numbered 11 to 26), 250 kbit/s, short packets. It's also the radio under **Thread**.
- **Zigbee** sits on top: network formation, mesh routing, security, and the **Zigbee Cluster Library (ZCL)**, a catalog of standard device behaviors ("temperature measurement," "on/off," "level control") so a sensor from one brand works with a hub from another.
- **Zigbee 3.0**, ratified at the end of 2015, unified the older application profiles into one, and is what most devices on shelves speak. The Connectivity Standards Alliance (CSA) announced **Zigbee 4.0** in November 2025, adding security and commissioning improvements, backward compatible with 3.0, alongside a sub-GHz long-range variant branded **Suzi**. Expect 3.0 devices for years.

#### Roles

```mermaid
flowchart TD
    C["Coordinator (USB stick on the Pi)"]
    R1["Router: smart plug"]
    R2["Router: ESP32-C6 on USB power"]
    R3["Router: mains-powered light"]
    E1["End device: soil temp sensor (battery)"]
    E2["End device: door sensor (battery)"]
    E3["End device: ESP32-H2 humidity node (battery)"]
    C --- R1
    C --- R2
    R1 --- R2
    R2 --- R3
    R1 --- E1
    R3 --- E2
    R2 --- E3
```

*Figure 14. A small Zigbee mesh. Routers relay for each other and for their sleepy end-device children; if one router dies, traffic finds another path.*

- **Coordinator:** exactly one per network. It forms the network, picks the channel, and usually acts as the **trust center** that hands out the network key. In a home or greenhouse setup, it's a USB adapter on the gateway.
- **Routers:** always-on devices (usually mains-powered: plugs, bulbs, repeaters) that relay messages and let new devices join through them.
- **End devices:** battery-powered, mostly asleep. Each has a **parent** router that holds its messages until it wakes and polls. End devices never relay.

The practical rule: **a mesh needs routers.** Ten battery sensors and a coordinator is a star, not a mesh, and the far ones will drop off. Add a couple of mains-powered Zigbee plugs or repeaters between the coordinator and the far end of the greenhouse.

#### Pairing and security

To add a device, you **permit join** on the coordinator for a limited time, then put the device in pairing mode (usually a long button press or a factory reset). The device joins, receives the network key encrypted, and announces itself. Zigbee 3.0 supports **install codes** (a per-device secret printed on the device) for more secure joining; use them where your coordinator supports it. Turn permit-join off when you're done.

#### The software: Zigbee2MQTT or ZHA

On a Raspberry Pi, two open-source options run a USB coordinator:

- **Zigbee2MQTT** is a Node.js application that bridges Zigbee devices to MQTT: each device becomes a topic like `zigbee2mqtt/greenhouse_soil_1` with a JSON payload. It supports thousands of device models, has a web front end, and fits perfectly into an MQTT-centric system like ours.
- **ZHA** (Zigbee Home Automation) is the Zigbee integration built into **Home Assistant**. Simplest if Home Assistant is your hub.

Coordinator hardware: USB sticks based on Silicon Labs EFR32 chips (Zigbee2MQTT's `ember` driver) or Texas Instruments CC2652/CC1352 chips (`zstack` driver) are the common choices; the Home Assistant Connect ZBT-2 (released November 2025) and several Sonoff dongles are popular examples. Check Zigbee2MQTT's supported-adapters page before buying, and **use a USB extension cable** to get the stick away from the Pi's USB 3 ports and metal case, which radiate noise in the 2.4 GHz band.

#### Making your own Zigbee devices

The **ESP32-C6** (Wi-Fi, BLE and 802.15.4) and **ESP32-H2** (BLE and 802.15.4, no Wi-Fi) can be real Zigbee devices. Espressif's Arduino core includes a Zigbee library with ready-made endpoint types (temperature sensor, light, switch and more), and ESP-IDF includes the full Zigbee SDK. The greenhouse's custom soil-temperature node in Section 28 is an ESP32-H2 end device.

#### Thread and Matter

**Thread** uses the same 802.15.4 radio but carries **IPv6**: every device has an IP address, and **border routers** (some smart speakers, hubs and the same USB sticks with different firmware) connect the Thread mesh to your LAN. **Matter** is an application standard (from the same CSA) that runs over Thread, Wi-Fi or Ethernet, so a device works with Apple, Google, Amazon and Home Assistant ecosystems alike; Matter 1.5 (November 2025) even added a soil sensor device type. For a new consumer product, Matter over Thread is where the industry is heading. For a DIY sensor network today, Zigbee has the larger, cheaper device catalog and very mature open-source tools. A single coordinator stick runs one protocol at a time: dedicate one adapter to Zigbee and another to Thread if you need both.

> **Try It Yourself (5 mins):** Look up which 2.4 GHz frequencies Zigbee channels 11, 15, 20, 25 and 26 use (channel $k$ is at $2405 + 5(k - 11)$ MHz) and which Wi-Fi channels 1, 6 and 11 occupy (about 22 MHz wide, centered at 2412, 2437 and 2462 MHz). Which Zigbee channels fall in the gaps? Answer in Appendix D.

### 22. CAN Bus: Frames, Arbitration, Bit Timing and CAN FD

**CAN** (Controller Area Network) was designed by Bosch in the 1980s so a car's many controllers could share one pair of wires in an electrically brutal environment. It's now in trucks, tractors, boats, elevators, robots, medical devices and industrial machines. Its tricks are worth learning even if you never touch a car.

#### The physical layer

Like RS-485, CAN (in its common high-speed form, ISO 11898-2) uses a twisted pair, **CAN_H** and **CAN_L**, terminated with **120 Ω at each end**. Unlike RS-485, there's no "driver enable" and no turn-taking by a master: any node may start sending whenever the bus is idle.

The bus has two states:

- **Recessive** (logic 1): nobody drives; both lines float at about 2.5 V, difference near 0 V.
- **Dominant** (logic 0): a transmitter pulls CAN_H up to about 3.5 V and CAN_L down to about 1.5 V, a difference of about 2 V.

If any node sends dominant, the bus is dominant: **0 beats 1**, like an open-drain wired-AND. That one property makes arbitration work.

#### Frames and IDs

A CAN message doesn't have a destination address. It has an **identifier** (11 bits in a standard frame, 29 in an extended one) that says *what* the message is ("pump status," "engine RPM"), and every node decides whether it cares. The ID also sets **priority**: lower IDs win.

![A classic standard CAN frame drawn as a bar divided into fields with their bit counts: start of frame 1, identifier 11, RTR, IDE and r0 3, DLC 4, data 0 to 64, CRC 15, CRC delimiter 1, ACK 2, end of frame 7 and interframe space 3. The identifier is marked as the arbitration field where the lowest ID wins.](figures/fig_can_frame.svg)

*Figure 15. A classic standard CAN frame, field by field, with sizes in bits. With 8 data bytes it's 108 bits plus 3 bits of interframe space, before bit stuffing.*

Other details that matter when you debug:

- **DLC** (data length code): 0 to 8 bytes in classic CAN.
- **Bit stuffing:** after five identical bits in a row, the transmitter inserts one opposite bit, so receivers can stay synchronized. Frames grow by up to about 20% depending on the data.
- **ACK:** any node that received the frame correctly drives the ACK slot dominant. A lonely node on a bus with nobody else powered gets no ACK, retransmits forever, and eventually reports errors. That's the number one "my CAN doesn't work on the bench" cause: **you need at least two nodes.**
- **Error handling:** nodes count errors. A node that keeps causing errors becomes "error passive," and eventually **bus-off**, disconnecting itself so it can't jam the bus. Your firmware should detect bus-off and recover (the `can_pump.ino` sketch does).

#### Arbitration: how everyone talks at once

Two nodes start transmitting at the same moment. Each sends its ID bit by bit *and listens to the bus at the same time*. While their bits match, nothing happens. At the first bit where one sends recessive (1) and the other dominant (0), the bus shows dominant; the node that sent 1 sees a 0, realizes it lost, and goes quiet instantly. The winner never notices: its frame continues undamaged. The loser retries when the bus is free.

![Top: CAN_H and CAN_L voltages for recessive and dominant bits, both near 2.5 V when recessive, 3.5 V and 1.5 V when dominant. Bottom: two nodes sending IDs 0x100 and 0x120 bit by bit. They match for the first five bits; at the sixth, node B sends recessive while node A sends dominant, so the bus shows dominant and node B stops transmitting. Node A's frame continues.](figures/fig_can_arbitration.svg)

*Figure 16. CAN's differential levels and non-destructive bitwise arbitration. The lower ID (0x100) wins without either node losing time.*

That's **non-destructive arbitration**: no collisions, no wasted bandwidth, and the most important messages (lowest IDs) always get through first. Assign IDs by priority: emergency stop low, routine telemetry high.

#### Bit rate and timing

All nodes on a bus must use the same bit rate. Common rates: 125, 250, 500 kbit/s and 1 Mbit/s. Cable length limits the rate, because arbitration requires a bit to reach the far end and the answer to come back within one bit time: rough rules of thumb are about 40 m at 1 Mbit/s, about 100 m at 500 kbit/s, about 250 m at 250 kbit/s and about 500 m at 125 kbit/s.

Inside a node, each bit is divided into **time quanta** (tq): a sync segment, propagation and phase segments, and the **sample point**, where the controller reads the bit (usually 75–87.5% of the way through). Controllers configure this from their clock with a prescaler. Libraries hide it for standard rates, but with an unusual crystal you'll meet it: an MCP2515 with an 8 MHz crystal at 250 kbit/s can use 16 tq per bit. `code/pi/can_timing.py` finds valid settings:

```text
$ python3 code/pi/can_timing.py 8000000 250000
clock 8 MHz, target 250 kbit/s, bit time 4 us
  prescaler   2: 16 tq/bit (1 + 13 + 2), sample point 87.5%
  prescaler   4:  8 tq/bit (1 + 5 + 2), sample point 75.0%
```

A node configured for the wrong bit rate doesn't just fail to receive: it sees every frame as errors and destroys traffic with error frames. Bit-rate mismatch is the first thing to check (Section 33).

#### CAN FD and CAN XL

**CAN FD** (flexible data rate) keeps classic arbitration but allows up to **64 data bytes** and switches to a faster bit rate (often 2–5 Mbit/s) during the data phase. **CAN XL**, included in the 2024 edition of ISO 11898-1, goes further, with data fields up to 2048 bytes. Classic CAN controllers can't read FD frames and treat them as errors, so don't mix them on one bus without care. For a few sensors and actuators, classic CAN at 125–500 kbit/s is plenty.

#### Higher layers

Raw CAN only defines frames. Real systems add a higher-layer protocol: **CANopen** in industrial automation, **SAE J1939** in trucks and agricultural machines, OBD-II diagnostics in cars. For your own project, a short written **ID table** (an interface control document: which ID, which node sends it, byte layout, units, rate) is your protocol.

> [!WARNING]
> **Leave vehicle buses alone.** Reading a car's OBD-II port with a proper adapter is fine; transmitting on a vehicle's CAN bus can disable brakes, airbags or steering assistance. Practice on your own two-node bench bus.

> **Try It Yourself (10 mins):** (a) How long is one bit at 500 kbit/s? (b) A standard frame with 8 data bytes is 111 bits before stuffing including interframe space: how many such frames per second fit on a 250 kbit/s bus, assuming about 20% stuffing overhead? (c) Run `can_timing.py` for an 80 MHz clock at 125 kbit/s and pick a setting with a sample point near 87.5%. Answers in Appendix D.

### 23. CAN in Practice: ESP32 TWAI, MCP2515 on a Pi, and SocketCAN

#### Transceivers

Your MCU's CAN controller speaks logic levels (TX and RX). A **transceiver** chip converts them to the differential bus. Two popular module families:

| Transceiver | Supply | Logic levels | Notes |
| :--- | :--- | :--- | :--- |
| SN65HVD230 (and siblings 231/232) | 3.3 V | 3.3 V | Matches ESP32 and Pi directly; the usual choice |
| TJA1050 / MCP2551 class | 5 V | 5 V output on RXD | Needs a level shifter on RXD for a 3.3 V MCU; newer 5 V parts with a separate logic-supply pin avoid that |

Many cheap modules include a 120 Ω terminator (sometimes on a jumper). Only the two end nodes should have it in circuit.

#### ESP32: TWAI

Espressif calls its CAN controller **TWAI** (two-wire automotive interface), for trademark reasons; it's classic CAN 2.0 compatible on most ESP32 chips, and on the ESP32-C5 it also supports CAN FD through ESP-IDF's newer `esp_twai.h` driver. You connect any GPIO to the transceiver's D (TX) and R (RX) pins. The pump controller in Part 5 uses the classic `driver/twai.h` API directly from an Arduino sketch for simplicity and compatibility across Arduino-ESP32 3.x and 4.x (ESP-IDF 5.5+/6.x emits a deprecation warning pointing to `esp_twai.h`, which new ESP-IDF projects should adopt):

```cpp
#include "driver/twai.h"

twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT(GPIO_NUM_5, GPIO_NUM_18, TWAI_MODE_NORMAL);
twai_timing_config_t  t = TWAI_TIMING_CONFIG_250KBITS();
twai_filter_config_t  f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
twai_driver_install(&g, &t, &f);
twai_start();

twai_message_t tx = {};
tx.identifier = 0x120;          // pump status
tx.data_length_code = 4;
tx.data[0] = 1;                 // pump on
twai_transmit(&tx, pdMS_TO_TICKS(10));
```

The full sketch, `code/esp32/can_pump/can_pump.ino`, receives commands on ID 0x100, sends status on 0x120 every second, recovers from bus-off, and **turns the pump off if commands stop arriving for 30 seconds**. That last line is the most important one in the file: a controller that loses contact should fail safe.

#### Raspberry Pi: MCP2515 and SocketCAN

The Pi has no CAN controller, so you add one: the **MCP2515** is an SPI-connected CAN controller, available on HATs and small modules paired with a transceiver. Linux has a driver, which makes the board appear as a network interface. Pick a HAT or module whose logic runs at 3.3 V (many cheap MCP2515 + TJA1050 boards run everything at 5 V and need modification to be safe on Pi GPIO).

Enable it in `/boot/firmware/config.txt` (values must match your board's crystal and interrupt pin):

```ini
dtparam=spi=on
dtoverlay=mcp2515-can0,oscillator=8000000,interrupt=25
```

Reboot, then bring the interface up with `ip` and use **can-utils**, the standard SocketCAN command-line tools:

```bash
sudo apt install can-utils
sudo ip link set can0 up type can bitrate 250000
ip -details -statistics link show can0   # state ERROR-ACTIVE is good; also shows error counters

candump -t a can0                       # watch all traffic with timestamps
cansend can0 100#01                     # ID 0x100, one data byte 0x01: pump on
cansend can0 100#00                     # pump off
cangen can0 -I 7FF -L 8 -g 100          # generate test traffic at low priority
```

**SocketCAN** is the Linux idea that CAN interfaces are network interfaces like `eth0`, so the same tools and the same code work with an MCP2515, a USB-CAN adapter, or a virtual bus. That last one is perfect for learning without hardware:

```bash
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan && sudo ip link set vcan0 up
candump vcan0 &       # in one terminal
cansend vcan0 120#01035200
```

In Python, the **python-can** library reads and writes SocketCAN directly; Section 29 uses it to watch and test the greenhouse CAN link from the Pi.

> **Try It Yourself (10 mins):** On any Linux machine (a Pi, a VM, or WSL with vcan support), create `vcan0`, start `candump vcan0`, and send the frames above. Then send `120#01035200` and decode it using the pump status layout in `can_pump.ino` (byte 0 = pump on, bytes 1–2 = flow in mL/min, big-endian). What flow does it report? Answer in Appendix D.

## Part 5: The Greenhouse Monitoring Network

### 24. The Plan: Requirements, Architecture and Parts List

Time to build something real. Priya runs a small community greenhouse and a potting workshop next to it. Last spring a heater failed on a cold night and she lost a bench of seedlings; in summer, the far end overheats while the door end is fine, and nobody notices the soil drying until the leaves droop. She wants to *know* what's happening, get a phone alert when something goes wrong, and water the seedling bench automatically. You're building it.

This part walks through the whole system in seven sections. Every piece uses a skill from Parts 2–4, and the code is in the repository under `code/`.

#### Requirements (write them down first)

1. Air temperature and humidity at two points: the hot far end and the potting bench.
2. Soil moisture, soil temperature and conductivity (a rough proxy for fertilizer level) in the seedling bed, from a rugged probe that tolerates wet soil.
3. A door sensor and a couple of cheap temperature sensors in the cold frames outside, on batteries, lasting a season or more.
4. A 12 V pump that waters the seedling bed, controlled from the dashboard or automatically, and **guaranteed to stop** if anything loses contact.
5. A dashboard Priya can open on her phone, and alerts for frost risk, overheating, dry soil and any sensor going silent.
6. Everything runs on the local network; it keeps working if the internet is down.

#### Architecture

![Architecture of the greenhouse network. In the greenhouse: a climate node (ESP32 with BME280) and a bench node (ESP32) connect over Wi-Fi MQTT to the Mosquitto broker on a Raspberry Pi 5 gateway. The bench node reads a soil probe over RS-485 Modbus and talks to a pump controller (ESP32 with a MOSFET) over CAN at 250 kbit/s. Battery Zigbee sensors and Zigbee router plugs form an 802.15.4 mesh to a USB coordinator running Zigbee2MQTT on the Pi, which publishes to the broker. The dashboard (Home Assistant or Node-RED) and alerts.py subscribe to the broker.](figures/fig_greenhouse_arch.svg)

*Figure 17. The greenhouse network. MQTT on the Pi is the hub: every sensor ends up as a topic, and the dashboard and alerts only ever talk to the broker.*

Why each link uses what it does:

- **Wi-Fi + MQTT** for the two ESP32 nodes: the greenhouse is in range of the workshop's access point, and MQTT is the common language.
- **RS-485 Modbus** for the soil probe, because rugged agricultural probes are sold that way, and a 20 m cable run along the bench would be too long for I2C.
- **CAN** between the bench node and the pump controller: the pump sits in a wet corner next to a 12 V supply and a noisy motor, 10 m away. CAN's differential signaling and built-in error handling make it a sturdy, wired control link with no Wi-Fi dependency, and the pump controller's failsafe can trust it.
- **Zigbee** for the battery sensors: years-scale battery life, cheap off-the-shelf sensors, and a mesh that reaches the cold frames.

#### Topic plan

Decide your MQTT topics before writing code. It's your system's API.

| Topic | Publisher | Payload |
| :--- | :--- | :--- |
| `greenhouse/climate-1/climate` | Climate node | `{"t":24.1,"rh":61.0,"p":1009.2,"boot":12,"rssi":-67,"fw":"1.0.0","ok":true}` |
| `greenhouse/soil-1/soil` | Bench node | `{"moisture":31.4,"t":22.5,"ec":412}` |
| `greenhouse/pump-1/set` | Dashboard, automations | `ON` or `OFF` |
| `greenhouse/pump-1/state` | Bench node (from CAN) | `{"on":true,"flow_ml_min":850,"faults":0}` |
| `greenhouse/<node>/status` | Each node (retained, last will) | `online` / `offline` |
| `greenhouse/alerts/<name>` | alerts.py (retained) | `{"alert":"too_hot","active":true,...}` |
| `zigbee2mqtt/<friendly name>` | Zigbee2MQTT | Device JSON, e.g. `{"temperature":3.8,"battery":96}` |

#### Parts list

| Qty | Part | Role |
| :--- | :--- | :--- |
| 1 | Raspberry Pi 5 (4 GB is plenty), official PSU, SSD or high-endurance microSD, case | Gateway |
| 1 | USB Zigbee coordinator + USB extension cable | Zigbee network |
| 3 | ESP32 dev boards (classic or S3) | Climate, bench, pump controller |
| 1 | ESP32-H2 dev board | Custom Zigbee soil-temperature node |
| 1 | BME280 or SHT4x module | Air temperature and humidity |
| 1 | RS-485 soil moisture/temperature/EC probe (Modbus RTU) | Soil |
| 1 | 3.3 V RS-485 transceiver module (MAX3485-class) | Bench node |
| 2 | SN65HVD230 CAN transceiver modules | Bench node, pump controller |
| 1 | 12 V DC pump, 12 V supply, logic-level MOSFET, flyback diode, fuse | Watering |
| 1 | 12 V to 5 V buck module | Powers the pump controller from the pump supply |
| 2–4 | Zigbee temperature/humidity sensors, 1 door sensor, 1–2 Zigbee smart plugs (routers) | Off-the-shelf Zigbee |
| | Twisted-pair cable (for CAN and RS-485), IP-rated enclosures, cable glands, terminals | Installation |

#### The build order

Build in an order where each step can be tested alone: gateway first (so there's somewhere for data to land), then one sensor at a time, then actuation, then dashboards and alerts. Never build three things and test them together for the first time.

> **Try It Yourself (10 mins):** Sketch your own version of the architecture for a space you know (a dorm room, a garage, a shed). Which links would you make wired and which wireless? Write a topic table with at least five topics before you touch any code.

### 25. The Pi Gateway: Mosquitto, Users, ACLs and systemd

The gateway is the one computer in the system, so it gets the computer-grade care: updates, a sensible file system, services that restart themselves, and authentication.

#### Base setup

Flash Raspberry Pi OS Lite (64-bit) with Imager, preconfiguring hostname `greenhouse-pi`, your user, SSH key and Wi-Fi (or better, Ethernet back to the workshop). Then:

```bash
ssh sam@greenhouse-pi.local
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y mosquitto mosquitto-clients can-utils i2c-tools python3-venv git
sudo apt install -y unattended-upgrades          # automatic security updates
```

Give the Pi a **fixed address** (a DHCP reservation in the router is cleanest) because the ESP32s will connect to it by IP. The examples use the documentation address `192.0.2.10`; use your own.

#### Mosquitto with users and ACLs

Since version 2.0, Mosquitto only listens on localhost until you configure a listener, and it refuses anonymous clients on any listener you add. That's a safe default; keep it that way by giving each device its own username and password, and an **ACL** (access control list) that limits which topics it may touch. Create `/etc/mosquitto/conf.d/greenhouse.conf`:

```ini
listener 1883
allow_anonymous false
password_file /etc/mosquitto/passwd
acl_file /etc/mosquitto/acl
```

And `/etc/mosquitto/acl` (abridged; the full file is `code/pi/config/mosquitto-acl`):

```text
user climate-1
topic write greenhouse/climate-1/#
topic read greenhouse/ota/climate-1

user bench-1
topic write greenhouse/bench-1/#
topic write greenhouse/soil-1/#
topic write greenhouse/pump-1/state
topic read greenhouse/pump-1/set

user gateway
topic readwrite greenhouse/#
topic read zigbee2mqtt/#
```

Create the users (you'll be prompted for each password; generate long random ones with a password manager) and restart:

```bash
sudo mosquitto_passwd -c /etc/mosquitto/passwd climate-1      # -c creates the file: first user only
sudo mosquitto_passwd /etc/mosquitto/passwd bench-1
sudo mosquitto_passwd /etc/mosquitto/passwd gateway
sudo mosquitto_passwd /etc/mosquitto/passwd zigbee2mqtt
sudo chown root:mosquitto /etc/mosquitto/passwd /etc/mosquitto/acl
sudo chmod 640 /etc/mosquitto/passwd /etc/mosquitto/acl
sudo systemctl restart mosquitto && systemctl status mosquitto --no-pager
```

Test it from two SSH sessions:

```bash
mosquitto_sub -h localhost -u gateway -P '<gateway password>' -t 'greenhouse/#' -v
mosquitto_pub -h localhost -u climate-1 -P '<climate password>' \
  -t greenhouse/climate-1/climate -m '{"t":24.1}'
```

The subscriber prints the message. Now try publishing to `greenhouse/pump-1/set` as `climate-1`: nothing arrives, because the ACL drops it. And a client with no username is refused outright with "not authorised." (Both behaviors were tested against Mosquitto 2.1 while writing this guide.) That ACL is what stops a compromised climate node from turning on the pump.

> [!NOTE]
> **Plain MQTT on 1883 is unencrypted.** On a dedicated IoT network inside one building, many installations accept that. If the traffic crosses a network you don't control, add a TLS listener on port 8883 with a certificate and have clients verify it. Never expose the broker to the internet directly; use a VPN to reach it remotely.

#### Running your own code as a service

The alert script (`code/pi/alerts.py`, Section 30) must survive reboots and crashes. That's **systemd**'s job:

```ini
# /etc/systemd/system/greenhouse-alerts.service
[Unit]
Description=Greenhouse MQTT alert service
After=network-online.target mosquitto.service
Wants=network-online.target

[Service]
User=sam
WorkingDirectory=/home/sam/greenhouse
EnvironmentFile=/home/sam/greenhouse/alerts.env
ExecStart=/home/sam/greenhouse/.venv/bin/python /home/sam/greenhouse/alerts.py --host localhost
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

The MQTT password lives in `alerts.env` (permissions 600), not in the script or the unit file. Then:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now greenhouse-alerts
journalctl -u greenhouse-alerts -f        # follow its log
```

The Pro Enough Guide to System Administration covers systemd, logs and backups in depth; the Pro Enough Guide to Bash Scripting helps with the small glue scripts every gateway accumulates.

#### Protect the storage

SD cards wear out under constant small writes. Use an SSD (the Pi 5 supports NVMe through an M.2 HAT) or a high-endurance card, keep logs from growing forever (`journald`'s `SystemMaxUse=` setting), and **back up** the configuration directories (`/etc/mosquitto`, the Zigbee2MQTT `data` folder, your code) somewhere else. The Zigbee2MQTT data folder holds the network key: lose it and you re-pair every device.

> **Try It Yourself (15 mins):** On any Linux machine or Pi, install Mosquitto, create two users and an ACL where `sensor` may only write `lab/sensor/#` and `viewer` may only read `lab/#`. Prove with `mosquitto_pub` and `mosquitto_sub` that `sensor` cannot publish to `lab/actuator/set`.

### 26. The Climate Node: Sensor, MQTT and Deep Sleep

The far end of the greenhouse gets the climate node: an ESP32 and a BME280 in a ventilated enclosure, publishing every five minutes and sleeping in between.

#### Wiring

| BME280 module | ESP32 |
| :--- | :--- |
| VIN (3.3 V) | 3V3 |
| GND | GND |
| SDA | GPIO 21 |
| SCL | GPIO 22 |

Most BME280 breakouts include pull-ups and a regulator. Run the I2C scanner (Section 17) first: you should see 0x76 or 0x77. If you see nothing, stop and fix that before writing anything else.

#### Secrets out of the source

Wi-Fi and MQTT credentials go in `secrets.h`, which is listed in `.gitignore`. The repository only contains `secrets.example.h` with obviously fake values:

```cpp
// secrets.example.h -- copy to secrets.h and fill in. secrets.h is in .gitignore.
#define WIFI_SSID      "greenhouse-iot"
#define WIFI_PASSWORD  "change-me-not-a-real-password"
#define MQTT_HOST      "192.0.2.10"
#define MQTT_USER      "climate-1"
#define MQTT_PASSWORD  "change-me-too"
```

It's a small habit that prevents a classic leak: someone pushes their firmware to a public GitHub repo with the Wi-Fi password inside.

#### The firmware's life cycle

Because the node deep-sleeps, all the work happens in `setup()`, once per wake:

```mermaid
flowchart TD
    A["Wake (timer)"] --> B["Read BME280"]
    B --> C{"Wi-Fi within 10 s?"}
    C -- No --> Z["Deep sleep 5 min"]
    C -- Yes --> D{"MQTT connect?"}
    D -- No --> Z
    D -- Yes --> E["Publish status and JSON reading"]
    E --> F{"Retained OTA request for a new version?"}
    F -- Yes --> G["Download, verify, reboot into new firmware"]
    F -- No --> Z
```

*Figure 18. One wake cycle of the climate node. Every failure path ends in sleep, never in a loop that drains the battery.*

The key parts of `code/esp32/climate_node/climate_node.ino`:

```cpp
RTC_DATA_ATTR uint32_t bootCount = 0;   // survives deep sleep (not power loss)

void goToSleep() {
  mqtt.disconnect();
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);
  esp_sleep_enable_timer_wakeup(SLEEP_US);
  esp_deep_sleep_start();               // never returns; next wake runs setup() again
}
```

```cpp
  // Last will: if we drop off unexpectedly, the broker marks us offline.
  if (!mqtt.connect(NODE_ID, MQTT_USER, MQTT_PASSWORD,
                    "greenhouse/" NODE_ID "/status", 1, true, "offline")) {
    goToSleep();
  }
  mqtt.publish("greenhouse/" NODE_ID "/status", "online", true);
```

The payload includes `boot` (a wake counter: if it resets to 1 unexpectedly, the node lost power or crashed), `rssi` (Wi-Fi signal strength: below about −80 dBm, expect trouble), `fw` (firmware version, so you know what's deployed) and `ok` (whether the sensor answered). Diagnostics in every message cost a few bytes and save hours later.

Compile and flash (the sketch compiled against Arduino-ESP32 core 4.0.0 at about 1 MB, comfortably within the default partition):

```bash
cp secrets.example.h secrets.h && nano secrets.h
arduino-cli compile -b esp32:esp32:esp32 --upload -p /dev/ttyUSB0 .
```

Then watch `greenhouse/climate-1/climate` in `mosquitto_sub`.

#### Placement and enclosure

A temperature sensor in direct sun reads the temperature of its own box, not the air. Mount it in the shade, in a ventilated **radiation shield** (stacked white plates, or a white louvered box) about plant height. Keep the ESP32 out of the shield if you can: its own heat skews readings by a degree or more. Bring the cable in from below through a gland so water can't run down into the box.

#### MicroPython alternative

If you prefer Python, `code/micropython/climate_node.py` does the same job on an ESP32 or Pico 2 W in about 60 lines with `umqtt.simple` and `machine.deepsleep()`, using an analog TMP36-type sensor to stay dependency-free. Swap in a BME280 driver from micropython-lib or a community package for humidity.

> **Try It Yourself (10 mins):** Change the climate node's sleep from 5 minutes to 1 minute and estimate the new battery life with the formula from Section 18 (awake 2 s at 80 mA, asleep 15 µA, 2,000 mAh). Then decide: does Priya need 1-minute data for a greenhouse? What would you choose, and why? Answer in Appendix D.

### 27. The Bench Node and the RS-485 Modbus Soil Probe

The bench node is USB-powered and always on. It reads the soil probe over RS-485, talks to the pump controller over CAN (Section 29), and bridges both to MQTT. Start with the soil probe alone.

#### Step 1: prove the probe from the Pi

Before any firmware, plug a USB-RS485 adapter into the Pi or laptop, wire the probe's A/B to the adapter's A/B, power the probe from its required supply (many want 5–24 V DC; read the label), and poll it:

```bash
uv run --with pyserial python code/pi/modbus_rtu.py /dev/ttyUSB0 9600 1
```

If you get a list of three numbers, you know the address, baud rate and register map. If you get a timeout, try the other common baud rate (4800 or 9600), the other address (many probes ship as 1), and swap A and B. If you get a CRC error, check termination and the ground connection. Keep notes: this is the probe's real-world interface spec.

#### Step 2: wire the transceiver

| MAX3485 module | ESP32 bench node |
| :--- | :--- |
| VCC | 3V3 |
| GND | GND (and to the probe's power ground) |
| DI | GPIO 17 (TX2) |
| RO | GPIO 16 (RX2) |
| DE and /RE (tied) | GPIO 4 |
| A, B | Twisted pair to the probe, 120 Ω across A/B at the far end |

With only one probe and a few meters of cable at 9600 baud, termination is forgiving; add it anyway, because next season there will be three probes and 30 m of cable. If your module has a termination jumper, the bench node is one end of the bus, so leave it in. Check for biasing resistors on the module; you want them at exactly one place.

#### Step 3: the firmware

The core of `code/esp32/modbus_soil/modbus_soil.ino` is the transmit-then-listen dance:

```cpp
  digitalWrite(DE_RE_PIN, HIGH);                    // driver on: we talk
  Serial2.write(req, sizeof(req));
  Serial2.flush();                                  // wait until the last stop bit is out
  digitalWrite(DE_RE_PIN, LOW);                     // driver off: we listen
```

followed by a read with a 200 ms timeout, a check for an exception reply, the CRC check, and decoding. The error codes are designed for troubleshooting: −1 means nothing came back at all (wiring, A/B, baud, address), −3 means something came back corrupted (termination, noise, baud close but wrong), and −10x is a Modbus exception (the wiring is fine; you asked for something the probe doesn't have).

The bench node's full sketch, `code/esp32/bench_node/bench_node.ino`, polls the probe every 30 seconds and publishes to `greenhouse/soil-1/soil`, or `{"error":-1}` if the read fails, so the dashboard can show *why* data is missing rather than just a gap.

#### Calibrating soil moisture

Low-cost probes report "volumetric water content," but their accuracy depends on soil type. A quick two-point check helps: note the reading in the bed when it's as dry as you'd ever let it get, and after a thorough watering once it has drained for an hour. Those two numbers become the "too dry" and "fine" thresholds in the alerts, which is what Priya actually cares about. (The Pro Enough Guide to Lasers, Sonar & Sensing Devices goes much deeper on calibration and noise.)

> [!TIP]
> **Log raw numbers too.** Store the raw register values alongside the converted ones for the first few weeks. If you later discover the scale factor is wrong, you can fix history instead of throwing it away.

> **Try It Yourself (10 mins):** A second probe arrives, factory-set to address 1, the same as the first. Using the probe's manual (or a typical one: many use a write to a holding register to change the address), describe the procedure to give it address 2 safely, and explain why you must do it with only that probe connected. Answer in Appendix D.

### 28. The Zigbee Sensors: Coordinator, Zigbee2MQTT and an ESP32-H2 Node

The outdoor cold frames and the greenhouse door get battery Zigbee sensors. One custom node, an ESP32-H2 measuring soil temperature in a cold frame, shows how to build your own.

#### Install the coordinator

Plug the Zigbee USB adapter into the Pi **through a USB extension cable**, away from the USB 3 ports and the Pi's metal case. Find its stable device path:

```bash
ls -l /dev/serial/by-id/
```

Use that `/dev/serial/by-id/...` path, not `/dev/ttyUSB0`, which can change between reboots. Flash the adapter with the Zigbee coordinator firmware its vendor recommends for Zigbee2MQTT (many ship with it).

#### Install Zigbee2MQTT

Follow the current Zigbee2MQTT installation guide for Linux (it runs as a Node.js app under systemd, or in Docker). Its configuration file is short; the important parts are:

```yaml
mqtt:
  base_topic: zigbee2mqtt
  server: mqtt://localhost:1883
  user: '!secret.yaml user'
  password: '!secret.yaml password'
serial:
  port: /dev/serial/by-id/usb-EXAMPLE_Zigbee_Adapter_0001-if00-port0   # yours differs
  adapter: ember          # Silicon Labs EFR32 sticks; TI CC2652/CC1352 sticks use zstack
advanced:
  channel: 25             # clear of Wi-Fi channels 1, 6 and 11
  network_key: GENERATE
  pan_id: GENERATE
  ext_pan_id: GENERATE
frontend:
  enabled: true
  port: 8080
homeassistant:
  enabled: true           # publish discovery messages so Home Assistant sees every device
```

The MQTT credentials live in a separate `secret.yaml`, and `GENERATE` makes Zigbee2MQTT create a random network key on first start. **Choose the channel before pairing anything**: changing it later forces every device to re-pair. Check which Wi-Fi channel your access point uses and pick a Zigbee channel in the gap (Appendix D, Section 21's exercise).

#### Pair the off-the-shelf sensors

Open the Zigbee2MQTT web front end (port 8080), click **Permit join** (it times out automatically), and put each sensor into pairing mode (usually by holding its button until an LED blinks). Pair **routers first** (the smart plugs), placed between the Pi and the far end of the greenhouse, then the battery sensors near where they'll live so they pick a good parent. Give each device a **friendly name** like `coldframe_1_temp` or `greenhouse_door`; that becomes its MQTT topic:

```bash
mosquitto_sub -h localhost -u gateway -P '<gateway password>' -t 'zigbee2mqtt/#' -v
# zigbee2mqtt/coldframe_1_temp {"battery":96,"humidity":71.2,"linkquality":120,"temperature":3.8}
```

Note `linkquality` and `battery`: both belong on the dashboard.

#### Build a custom Zigbee device on an ESP32-H2

The ESP32-H2 has an 802.15.4 radio and no Wi-Fi, which is exactly right for a battery sensor. Espressif's Arduino core includes a Zigbee library. `code/esp32/zigbee_temp/zigbee_temp.ino` creates a temperature-sensor endpoint, joins the network and reports readings:

```cpp
#include "Zigbee.h"

ZigbeeTempSensor zbTemp = ZigbeeTempSensor(10);   // endpoint 10

void setup() {
  zbTemp.setManufacturerAndModel("ProEnough", "GreenhouseTemp");
  zbTemp.setMinMaxValue(-20, 60);
  Zigbee.addEndpoint(&zbTemp);
  if (!Zigbee.begin()) ESP.restart();             // joins a network that permits joining
  while (!Zigbee.connected()) delay(200);
  zbTemp.setReporting(1, 300, 0.5);               // report every 1..300 s, or on a 0.5 C change
}
```

Build it with the Zigbee options selected (in the IDE: **Tools > Zigbee mode: Zigbee ED (end device)** and a Zigbee partition scheme):

```bash
arduino-cli compile -b "esp32:esp32:esp32h2:ZigbeeMode=ed,PartitionScheme=zigbee" code/esp32/zigbee_temp
```

(The sketch compiled for the ESP32-C6 and H2 targets against core 4.0.0.) The example uses the chip's internal temperature sensor as a stand-in; for soil temperature, add a waterproof DS18B20-type probe. Permit join in Zigbee2MQTT, power the board, and it appears as a new device. Because Zigbee2MQTT doesn't know your homemade device's model, it may show it as unsupported until you add an **external converter** (a short JavaScript file describing the device); the Zigbee2MQTT docs walk through it. For a true low-power version, the end device should also sleep between reports; Espressif's sleepy-end-device examples show how.

> [!NOTE]
> **ESP32-C6 as a router.** Flashed with the "ZCZR" (coordinator/router) Zigbee mode, a USB-powered C6 can be a mesh router that also reports its own sensors: a handy way to extend the mesh to the far end of the greenhouse.

> **Try It Yourself (10 mins):** With Zigbee2MQTT running, open its **Map** view after the network has settled for an hour. Which sensors connect through a router, and which go straight to the coordinator? Move one smart plug and see how the map changes over the next day.

### 29. The CAN Link to the Pump Controller

The pump controller lives in a wet, electrically noisy corner with a 12 V pump. It has no Wi-Fi at all: its only connection is a 10 m twisted pair carrying CAN to the bench node. That separation is deliberate: the thing that can flood the floor has the simplest, most predictable software in the system.

#### The interface control document

Before writing code, write the tiny protocol down. This is the whole ICD for the greenhouse CAN bus, 250 kbit/s, standard 11-bit IDs:

| ID | Sender | Rate | Bytes | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| 0x100 | Bench node | Every 10 s and on change | 0: 1 = pump on, 0 = off | Pump command |
| 0x120 | Pump controller | 1 Hz | 0: pump on; 1–2: flow mL/min (big-endian); 3: fault bits | Pump status |

The command has a lower ID than the status, so it wins arbitration (Section 22). If you later add an emergency-stop button node, give it an even lower ID, say 0x010.

#### Wiring

| SN65HVD230 module | ESP32 (each node) |
| :--- | :--- |
| 3V3, GND | 3V3, GND |
| CTX (D) | GPIO 5 |
| CRX (R) | GPIO 18 |
| CANH, CANL | Twisted pair to the other node |

Put a **120 Ω** terminator at both ends (the two modules, if they have them). Run a ground conductor alongside the pair, since the two nodes are powered from different supplies. With everything unpowered, measure CANH to CANL: about **60 Ω** means two terminators, about 120 Ω means one is missing.

The pump side: the pump controller's ESP32 drives a logic-level MOSFET low-side switch (Section 9) with a flyback diode across the pump and a fuse in the 12 V line. A small buck converter makes 5 V for the ESP32 from the 12 V supply. Everything goes in an IP-rated enclosure with cable glands, mounted above the floor.

#### The failsafe

The most important logic in `code/esp32/can_pump/can_pump.ino` is the part that does nothing exciting:

```cpp
  if (pumpOn && millis() - lastCommand > COMMAND_TIMEOUT_MS) {
    pumpOn = false;                                  // lost contact: stop watering
    digitalWrite(PUMP_PIN, LOW);
  }
```

The pump only runs while it keeps hearing "on." If the bench node crashes, the cable is cut, or the gateway is rebooted mid-watering, the pump stops within 30 seconds. The bench node, in turn, repeats the current command every 10 seconds. This **heartbeat plus timeout** pattern is the core of safe remote actuation; use it everywhere something physical can go wrong. For extra safety, add a hardware limit too: a float switch in series with the pump, or a maximum run time enforced in the pump controller itself.

#### Testing the link from the Pi

Add a CAN HAT or USB-CAN adapter to the Pi, connected anywhere along the pair with a short stub (no terminator, since the Pi isn't at an end), and you can watch the bus:

```bash
sudo ip link set can0 up type can bitrate 250000
candump -t a can0
#  (2026-12-08 09:14:02.118)  can0  120   [4]  00 00 00 00
#  (2026-12-08 09:14:02.990)  can0  100   [1]  01
#  (2026-12-08 09:14:03.118)  can0  120   [4]  01 03 52 00
```

The last line decodes as: pump on, flow 0x0352 = 850 mL/min, no faults. `code/pi/can_monitor.py` decodes frames with python-can, and has a self-test that runs on a virtual bus with no hardware:

```text
$ uv run --with python-can python code/pi/can_monitor.py --selftest
pump saw -> pump command: ON
pi saw   -> pump status: ON, flow 850 mL/min, faults 0x00
```

#### Bridging to MQTT

The bench node does the bridging: an MQTT message `ON` on `greenhouse/pump-1/set` becomes a CAN frame `0x100 [01]`, and every `0x120` status frame becomes JSON on `greenhouse/pump-1/state`. The ACL from Section 25 means only the dashboard and automations (via the `homeassistant` or `gateway` user) can publish pump commands.

> **Try It Yourself (10 mins):** Unplug the CAN cable while the pump is running (with the pump outlet in a bucket). Time how long it keeps running. Then plug it back in and confirm the status frames resume. Write the result in your notebook: you've just tested your failsafe, which most hobby projects never do.

### 30. Dashboard, Alerts and OTA: Home Assistant and Node-RED

Data nobody looks at is just a warm Pi. The last step turns MQTT topics into a dashboard on Priya's phone and alerts that wake her up when frost is coming.

#### Option 1: Home Assistant

**Home Assistant** is the dominant open-source home automation platform, and it handles greenhouses just as well. Its supported installation methods are **Home Assistant OS** (a dedicated appliance OS, ideal on its own Pi) and **Home Assistant Container** (Docker, alongside your other services); the older "Core" and "Supervised" methods were deprecated in 2025. Add the **MQTT integration** pointed at your broker with its own user. Zigbee2MQTT's discovery messages make every Zigbee device appear automatically; for your ESP32 nodes, either publish MQTT discovery messages from the firmware or declare sensors in YAML:

```yaml
# configuration.yaml (excerpt)
mqtt:
  sensor:
    - name: "Greenhouse far end temperature"
      state_topic: "greenhouse/climate-1/climate"
      value_template: "{{ value_json.t }}"
      unit_of_measurement: "°C"
      device_class: temperature
    - name: "Seedling bed moisture"
      state_topic: "greenhouse/soil-1/soil"
      value_template: "{{ value_json.moisture }}"
      unit_of_measurement: "%"
  switch:
    - name: "Seedling pump"
      command_topic: "greenhouse/pump-1/set"
      state_topic: "greenhouse/pump-1/state"
      value_template: "{{ 'ON' if value_json.on else 'OFF' }}"
```

Then build a dashboard (cards for each reading, history graphs, the pump switch) and **automations**: "if seedling moisture is below 22% between 6:00 and 9:00, turn the pump on for 3 minutes." Home Assistant's companion app delivers phone notifications without any cloud service of your own.

#### Option 2: Node-RED

**Node-RED** is a flow-based visual programming tool: you wire "MQTT in" nodes to "function" and "gauge" nodes in a browser. Node-RED 5.0 shipped in June 2026 (it needs Node.js 22 or newer). For dashboards, install **FlowFuse Dashboard** (`@flowfuse/node-red-dashboard`), the successor to the original, now-deprecated `node-red-dashboard`. Node-RED shines for glue logic: "when the door has been open for 30 minutes and it's below 5 °C, send a message."

Either is fine. A common pattern is Home Assistant for the dashboard and phone app, and Node-RED (or plain Python) for unusual logic.

#### Alerts in plain Python

`code/pi/alerts.py` shows that alerting is not magic. It subscribes to `greenhouse/+/+`, keeps the latest reading per topic, and evaluates rules:

```python
RULES = {
    "too_hot": ("greenhouse/climate-1/climate", "t", lambda v: v > 35.0, "Air above 35 C"),
    "too_cold": ("greenhouse/climate-1/climate", "t", lambda v: v < 4.0, "Frost risk: air below 4 C"),
    "soil_dry": ("greenhouse/soil-1/soil", "moisture", lambda v: v < 20.0, "Soil below 20 % moisture"),
}
STALE_AFTER_S = 15 * 60          # a node silent for 15 minutes is an alert too
```

Two details make it useful rather than annoying: it only publishes when an alert **changes state** (raise once, clear once, no spam), and it raises a **stale data** alert when a node goes quiet, because "no news" from a sensor is bad news. Tested against a local Mosquitto broker:

```text
connected: Success
RAISE too_hot: Air above 35 C (now 36.2)
CLEAR too_hot: Air above 35 C (now 28.0)
```

Alerts land on retained topics under `greenhouse/alerts/`, where Home Assistant or Node-RED turns them into phone notifications.

#### Rolling out an OTA update

To update the climate node, build the new firmware with a new `FW_VERSION`, copy the `.bin` to a web server on the Pi, and publish a retained request:

```bash
arduino-cli compile -b esp32:esp32:esp32 --output-dir build code/esp32/climate_node
python3 -m http.server 8000 --directory build &     # quick test server only
mosquitto_pub -h localhost -u gateway -P '<gateway password>' -r \
  -t greenhouse/ota/climate-1 -m "1.0.1 http://192.0.2.10:8000/climate_node.ino.bin"
```

On its next wake, the node sees a version that isn't its own, downloads, flashes and reboots; its next message reports `"fw":"1.0.1"`. Clear the retained message afterward (publish an empty retained message to the topic). This plain-HTTP setup is for learning on a private network; Section 32 covers signed images and HTTPS for anything that matters.

> **Try It Yourself (15 mins):** Add a fourth rule to `alerts.py`: alert when any Zigbee sensor's `battery` drops below 20%. Hint: subscribe to `zigbee2mqtt/+` and handle a payload with a `battery` field. Test it with `mosquitto_pub` and a fake payload.

## Part 6: Real-World Embedded

### 31. Reliability: Watchdogs, Brownouts, ESD and Enclosures

A demo has to work once. A deployed device has to work at 3 a.m. in February after a power cut, with condensation on the board and nobody around. Reliability is a set of habits, and most of them are cheap.

#### Watchdogs

A **watchdog timer** is a hardware countdown that resets the chip unless your code "feeds" it regularly. If the firmware hangs (a deadlock, an infinite loop waiting for a sensor that died, a corrupted state), the watchdog fires and the device reboots into a known state. The ESP32 has a **task watchdog** you can attach your loop to:

```cpp
#include <esp_task_wdt.h>

void setup() {
  esp_task_wdt_config_t cfg = {.timeout_ms = 30000, .idle_core_mask = 0, .trigger_panic = true};
  esp_task_wdt_reconfigure(&cfg);
  esp_task_wdt_add(NULL);           // watch the task running loop()
}

void loop() {
  esp_task_wdt_reset();             // "I'm alive"
  // ... work that should never take 30 s ...
}
```

The bench node uses exactly this. Feed the watchdog only from the place that proves the whole system is healthy (the main loop), not from a timer interrupt, which would keep feeding it even when the loop is stuck. On the Pi, systemd's `Restart=on-failure` is the software equivalent for services, and the Pi also has a hardware watchdog that systemd can drive.

#### Brownouts and power

A **brownout** is a supply dip that's not quite a blackout. Chips misbehave below their minimum voltage, which can corrupt flash writes. The ESP32's **brownout detector** resets the chip cleanly instead; leave it enabled. If you see brownout resets, fix the power (Section 8): bigger supply, thicker wires, bulk capacitance. Don't disable the detector to make the message go away.

Also plan for the opposite: **power returning**. Every node should boot straight into normal operation, actuators default to **off** (that gate pull-down from Section 9), and the gateway's services start themselves. Test it: pull the plug on the whole system and plug it back in. Everything should come back without help.

#### Restart reasons and logging

The ESP32 can tell you why it last reset (`esp_reset_reason()`: power-on, brownout, watchdog, panic, deep-sleep wake). Publish it in the node's first message after boot. A dashboard full of "task watchdog" resets is a bug report written by your own hardware.

#### ESD and surge protection

Anything with a connector a person touches, or a cable that runs outdoors, needs protection:

- **TVS diodes** (transient voltage suppressors) on external I/O lines clamp ESD and surges before they reach the chip. Many RS-485 and CAN transceivers have robust ESD ratings, and dedicated protection parts exist for both buses.
- **Series resistors** (a few tens to hundreds of ohms) on GPIO lines that leave the board limit fault current.
- **Isolation** for long runs between buildings (isolated RS-485 and CAN transceivers).
- **Fuses** (or resettable PTC fuses) on every power input from a supply that can deliver more than your board can survive.

#### Enclosures, water and condensation

Greenhouses are hostile: humid, hot, sometimes freezing, with fertilizer in the air. Use an **IP-rated** enclosure (IP65 or better resists dust and water jets), **cable glands** sized to the cable, and mount boxes with cable entries at the bottom so water can't run in along the wires. Add a small **breather vent** (a membrane vent lets air through but not water) to reduce condensation from temperature swings, and a desiccant pack for good measure. For boards that live in damp air, a thin coat of **conformal coating** (a spray-on lacquer, masking connectors and sensors first) prevents corrosion and leakage currents.

#### The Pi's file system

A gateway that might lose power can run with a **read-only root file system** (Raspberry Pi OS's configuration tool offers an overlay file system option), writing only data to a separate partition or an SSD. At minimum: SSD or high-endurance card, bounded logs, and tested backups.

> **Try It Yourself (10 mins):** Add `esp_reset_reason()` to the climate node: publish it as a number in the JSON on the first wake after a non-deep-sleep reset. Then trigger a few resets (press EN, unplug USB, add a deliberate `while(true);` to cause a watchdog reset with the watchdog enabled) and record what each one reports.

### 32. IoT Security Basics

An IoT device is a small computer on your network that nobody updates. That's exactly why attackers love them. You don't need to be a security expert to avoid the classic mistakes; you need a short list and the discipline to follow it. (The Pro Enough Cybersecurity Primer covers the wider field.)

#### The essentials

1. **No default or shared passwords.** Every device and every service gets its own credential. The UK made this a legal requirement for consumer connectable products in April 2024 (the PSTI regime), and the European Union's Cyber Resilience Act imposes broader security duties, with vulnerability and incident reporting obligations applying from September 2026 and the main requirements from December 2027. If you ever sell a product, those rules apply to you; for a hobby project, they're simply good practice.
2. **Secrets out of source code.** Credentials live in `secrets.h` (ignored by Git), environment files with tight permissions, or a provisioning step, never in a public repo. If one leaks, rotate it.
3. **Least privilege.** The Mosquitto ACL from Section 25 means a stolen climate-node password can only publish fake temperatures, not run the pump or read everything.
4. **Segment the network.** Put IoT devices on their own Wi-Fi network or VLAN that can reach the broker but not your laptops. The Pro Enough Guide to IP Networking explains how.
5. **Nothing exposed to the internet.** No port forwarding to the Pi, the broker, Home Assistant or a device. Use a VPN (WireGuard, Tailscale-type tools) for remote access.
6. **Update.** `unattended-upgrades` on the Pi, regular updates to Home Assistant, Zigbee2MQTT and Node-RED, and an OTA path for your own firmware.

#### Signed updates

OTA is a remote code execution feature by design; make sure only *you* can use it:

- Download firmware over **HTTPS**, and have the device verify the server's certificate.
- Enable **secure boot** on the ESP32 (ESP-IDF's Secure Boot V2 verifies an RSA or ECDSA signature on every boot and every update), so the chip refuses unsigned firmware even if someone reaches the OTA mechanism. Pair it with **flash encryption** so a stolen device doesn't give up your Wi-Fi password. Both are one-way decisions that burn eFuses on the chip: practice on a spare board, keep your signing key safe and backed up, and read Espressif's security guide before enabling them in production.
- Keep rollback protection on, so a buggy update returns to the last good image.

#### Physical security

Anyone who can reach a device's USB port or UART pins can usually read and rewrite it, unless secure boot and flash encryption are on. For a greenhouse, that's an acceptable risk; for a product in a public place, it isn't.

#### Privacy

Sensors reveal behavior: a door sensor tells someone when the greenhouse is empty. Keep data local unless there's a reason to send it out, and if you do send it to a cloud service, know what the service does with it.

> [!IMPORTANT]
> **Security is a design input, not a feature.** It's ten times easier to give each device its own credential and ACL on day one than to retrofit them onto 20 deployed nodes.

> **Try It Yourself (10 mins):** Audit the greenhouse design: list every credential in the system (Wi-Fi, each MQTT user, Home Assistant, the Pi's SSH key, the Zigbee network key, an OTA signing key) and write where each one is stored and who could read it. Anything stored in two places, or in Git, is a finding.

### 33. My Board Doesn't Work, Now What?

It will happen. The sensor reads nothing, the bus is silent, the board resets every 40 seconds. Engineers who look like wizards aren't luckier; they follow a method. Work from the bottom up: **power, ground, clock, code, then buses.**

```mermaid
flowchart TD
    A["Something doesn't work"] --> B{"Correct voltage at the chip's power pins?"}
    B -- No --> B1["Fix power: supply, regulator, wiring, shorts"]
    B -- Yes --> C{"Grounds connected between all boards?"}
    C -- No --> C1["Add ground wires"]
    C -- Yes --> D{"Board runs a known-good sketch (blink + serial print)?"}
    D -- No --> D1["Toolchain, board selection, boot mode, flash"]
    D -- Yes --> E{"Bus device found (scanner, candump, Modbus poll)?"}
    E -- No --> E1["Bus checklist below + logic analyzer"]
    E -- Yes --> F["Your code: print, simplify, bisect"]
```

*Figure 19. The troubleshooting ladder. Don't skip rungs: a code bug and a missing ground look identical from the serial monitor.*

#### 1. Power first

Measure, don't assume. With the multimeter on DC volts, black probe on ground, check the 3.3 V pin *on the chip or module*, not just at the supply. Under load, during Wi-Fi transmit, it should stay above about 3.0 V. Symptoms of bad power: random resets, `Brownout detector was triggered`, works on USB but not on battery, works until the relay clicks. Feel for hot parts (carefully, with a fingertip hovering first): a hot regulator or chip means too much current or a short.

#### 2. Ground

Every board that exchanges signals must share ground. Use continuity mode to check ground between the two boards' GND pins. "It works when I touch it" is almost always a missing ground or a floating input.

#### 3. The serial monitor

Flash the simplest possible sketch: blink and print "alive" every second at 115200 baud. If that doesn't work, the problem isn't your code: check board selection, the USB cable (many are charge-only), the port, the baud rate setting in the monitor, and boot mode (ESP32 boards may need BOOT held during reset to accept a new upload). On ESP32, the boot messages at reset (visible at 115200 baud) include the reset reason: read them.

Then add prints. Print at the start of `setup()`, after each initialization step, and every time through the main paths of `loop()`. The last message before silence is where to look.

#### 4. The multimeter walk

With power on, walk your meter through the circuit in order: supply → regulator in → regulator out → chip VCC → each pull-up → each signal at idle. Write each reading next to the schematic. With power **off**, check resistances: termination (60 Ω on CAN or RS-485), pull-ups (the expected value from line to VCC), and continuity of every wire you think is connected. A breadboard row that isn't making contact shows up immediately.

#### 5. The logic analyzer

When a bus is involved, capture it. Is the controller sending anything at all? Is it the right speed? Does anyone ACK? A capture turns "the sensor doesn't answer" into "the address byte is 0xEC, which is 0x76 shifted left with the write bit; the sensor is at 0x77." PulseView's decoders save hours.

#### Bus-specific checklists

| Bus | Check, in order |
| :--- | :--- |
| **I2C** | Run the scanner. Nothing found: power to the sensor, GND, SDA/SCL swapped, pull-ups present (measure ~3.3 V idle on both lines), right pins in `Wire.begin()`. Found at an unexpected address: use that address, or check the address-select pin. Works at 100 kHz but not 400 kHz: pull-ups too weak or wires too long. Intermittent: too many pull-ups in parallel, or long wires. |
| **UART** | TX to RX crossed? Baud rate and format match? Common ground? Voltage levels match (no 5 V or RS-232 into a 3.3 V pin)? Garbage characters usually mean wrong baud. |
| **RS-485 / Modbus** | Timeout: swap A and B, check the device's baud rate, parity and address, check DE toggling with the analyzer (is DE dropping before the last byte is sent?). CRC errors: termination at both ends (measure 60 Ω), biasing at one place, ground reference, cable type. Exception reply: wiring is fine, check the register address (off-by-one) and function code (03 vs 04). |
| **CAN** | Only one node? It gets no ACK: you need two. Bit rate identical on every node? Measure 60 Ω between CANH and CANL with power off (120 Ω = missing terminator; 40 Ω = one too many). Transceiver powered, and its standby/silent pin (if any) in normal mode? Check `ip -details -statistics link show can0` for error counters and state; BUS-OFF means a node was causing errors: fix the cause, then recover. Idle bus voltage: both lines near 2.5 V. |
| **Zigbee** | Won't pair: is permit join on, and is the device fully factory-reset? Pair it close to the coordinator or a router. Drops off: weak mesh (add routers), coordinator stick too close to the Pi or a USB 3 port (use an extension cable), Wi-Fi overlap (check the Zigbee channel against your access point's channel). Battery device "unavailable": many report only every hour or so, so check the timeout settings before assuming it's dead. |
| **Wi-Fi / MQTT** | RSSI below about −80 dBm: move the node or the access point. Connects to Wi-Fi but not MQTT: broker IP and port, username and password, ACL allows the topic (check the broker log), firewall on the Pi. Works for a while then stops: no reconnect logic, or two devices using the same MQTT client ID (they keep kicking each other off). |

#### 6. Then, and only then, the code

Make the problem smaller. Comment out half the code; does it still fail? Swap in the library's own example sketch; does that work? Replace the sensor with a known-good one. Change one thing at a time, and write each change in your notebook. When you find it, write down the cause and the symptom: next time, you'll recognize it in seconds.

> [!TIP]
> **Explain it to a rubber duck.** Describe the problem out loud, step by step, to an inanimate object (or a patient friend). Halfway through "and then the ESP32 sends the address to..." you'll often hear the mistake yourself.

> **Try It Yourself (15 mins):** Break things on purpose, one at a time, on a working I2C sensor setup: remove the ground wire, swap SDA and SCL, remove the pull-ups (if your module lets you), and set the wrong address in code. Record exactly what the scanner and the sketch print for each. You've just built your own symptom table.

### 34. Where to Go Next

You now know enough to build, debug and ship a real sensor network. Here's where the paths lead.

- **Better boards and PCBs.** Design the greenhouse carrier board in KiCad: ESP32 module, buck regulator, RS-485 and CAN transceivers with TVS protection, screw terminals. Ordering your first board and having it work is a rite of passage.
- **Embedded C, properly.** Arduino hides a lot. Learn how registers, interrupts, linker scripts and memory really work: the Pro Enough Guide to C is the foundation, and ESP-IDF or the Pico C SDK are great places to practice.
- **Embedded Rust.** Rust's safety guarantees are a natural fit for firmware, and the ecosystem (Embassy, esp-hal for Espressif chips, rp-hal for the Pico) has matured fast; the Pro Enough Guide to Rust gets you ready.
- **RTOS work.** FreeRTOS tasks, queues and semaphores in ESP-IDF, or Zephyr, which many companies standardize on.
- **Low-power design.** Measure your node's sleep current with a power profiler, and design a board that sleeps in microamps.
- **More radios.** LoRa and LoRaWAN for kilometer-range, low-data sensors; Thread and Matter for consumer devices.
- **Industrial protocols.** Modbus TCP, CANopen, J1939, and the world of PLCs.
- **Sensors and signal processing.** The Pro Enough Guide to Lasers, Sonar & Sensing Devices goes deep on measurement, noise, filtering and calibration.
- **Linux at the edge.** The Pro Enough New User's Guide to Linux, the Guide to System Administration and the Guide to VMs, Docker & Kubernetes cover the gateway side.

And keep a project going. Embedded skills grow fastest when there's a real thing in a real place that needs to keep working.

> **Try It Yourself (open-ended):** Pick one improvement to the greenhouse system (a rain gauge on an interrupt pin, a second climate node on Zigbee instead of Wi-Fi, a LoRa link to a far field, a KiCad carrier board) and write a one-page plan: requirements, parts, topics or IDs, test steps. Then build it.

## Appendix A: The "Pro Enough" Embedded Cheat Sheet

Grouped by job. The section number tells you where the full story lives.

### Electronics formulas

| You want | Formula | Notes |
| :--- | :--- | :--- |
| Ohm's law | $V = IR$ | Section 5 |
| Power | $P = VI = I^2R = V^2/R$ | Resistor and regulator heat |
| LED series resistor | $R = (V_s - V_F)/I$ | 2–5 mA is plenty for modern LEDs |
| Voltage divider | $V_{out} = V_{in} \cdot R_2/(R_1+R_2)$ | One-way level shifting, battery sensing (Sections 6, 16) |
| LDO heat | $P = (V_{in} - V_{out}) \cdot I$ | Use a buck converter for big drops (Section 8) |
| Battery life | capacity (mAh) / average current (mA) = hours | Real life is shorter (Section 18) |
| Average current (sleepy node) | $(I_a t_a + I_s t_s)/(t_a + t_s)$ | Awake time usually dominates |
| ADC step (LSB) | $V_{ref}/2^n$ | 12-bit at 3.3 V ≈ 0.8 mV |
| I2C pull-up range | $R_{min} = (V_{DD} - 0.4)/3\ \text{mA}$, $R_{max} = t_r/(0.85\, C_b)$ | $t_r$: 1000 ns at 100 kHz, 300 ns at 400 kHz |
| UART byte time | 10 bits / baud (8N1) | 86.8 µs at 115,200 |
| Modbus character / gap | 11 bits / baud; gap = 3.5 chars | Fixed 1.75 ms above 19,200 baud |
| CAN bit time | 1 / bit rate | 4 µs at 250 kbit/s |

### Pin and wiring rules

| Rule | Why |
| :--- | :--- |
| Never put 5 V on a 3.3 V pin | ESP32, Pico and Pi GPIO are not 5 V tolerant (Section 6) |
| Every input gets a pull-up or pull-down | Floating inputs read garbage (Section 7) |
| GPIO pins are signals, not power | Use a MOSFET for anything over a few mA (Section 9) |
| Flyback diode across every coil and motor | Inductive spikes kill transistors |
| Pull-down on MOSFET gates | Loads stay off while the MCU boots |
| 100 nF decoupling at every chip's power pin | Local energy for switching spikes (Section 8) |
| Share ground between boards | Signals are relative to ground |
| Cross UART TX to RX | Each side's output feeds the other's input |
| 120 Ω at both ends of RS-485 and CAN, nowhere else | Measure 60 Ω across the pair, power off |

### Toolchain commands

| Job | Command |
| :--- | :--- |
| Add ESP32 boards to arduino-cli | `arduino-cli config add board_manager.additional_urls https://espressif.github.io/arduino-esp32/package_esp32_index.json` then `arduino-cli core update-index && arduino-cli core install esp32:esp32` |
| Find boards and ports | `arduino-cli board list` |
| Compile and upload | `arduino-cli compile -b esp32:esp32:esp32 -u -p /dev/ttyUSB0 <sketch>` |
| Serial monitor | `arduino-cli monitor -p /dev/ttyUSB0 -c baudrate=115200` |
| List board options | `arduino-cli board details -b esp32:esp32:esp32c6` |
| PlatformIO build / flash / monitor | `pio run`, `pio run -t upload`, `pio device monitor` |
| ESP-IDF | `idf.py set-target esp32c6`, `idf.py build`, `idf.py -p PORT flash monitor` |
| Flash MicroPython on ESP32 | `esptool --port PORT erase-flash`, then `esptool --port PORT write-flash <offset> <file>.bin` |
| MicroPython REPL, copy, install | `mpremote repl`, `mpremote cp main.py :main.py`, `mpremote mip install umqtt.simple` |

### Raspberry Pi

| Job | Command |
| :--- | :--- |
| Enable I2C, SPI, serial | `sudo raspi-config` (Interface Options) |
| Pin diagram | `pinout` |
| Project venv seeing system GPIO libs | `python3 -m venv --system-site-packages .venv` |
| Scan I2C bus 1 | `i2cdetect -y 1` |
| Inspect GPIO lines | `gpiodetect`, `gpioinfo` |
| Service status and logs | `systemctl status <unit>`, `journalctl -u <unit> -f` |
| Stable USB serial names | `ls -l /dev/serial/by-id/` |

### MQTT (Mosquitto)

| Job | Command |
| :--- | :--- |
| Watch everything under a topic | `mosquitto_sub -h HOST -u USER -P PASS -t 'greenhouse/#' -v` |
| Publish | `mosquitto_pub -h HOST -u USER -P PASS -t TOPIC -m 'payload'` |
| Publish retained / clear retained | add `-r`; clear with `-r -n` (empty message) |
| Add a user | `sudo mosquitto_passwd /etc/mosquitto/passwd USER` |
| Wildcards | `+` = one level, `#` = everything below |

### Modbus RTU

| Function | Code | Notes |
| :--- | :--- | :--- |
| Read coils / discrete inputs | 0x01 / 0x02 | Bits |
| Read holding / input registers | 0x03 / 0x04 | 16-bit words, big-endian |
| Write single coil / register | 0x05 / 0x06 | |
| Write multiple coils / registers | 0x0F / 0x10 | |
| Exception reply | function + 0x80 | 01 illegal function, 02 illegal address, 03 illegal value, 04 device failure |
| Frame | addr, fn, data, CRC (low byte first) | CRC-16, init 0xFFFF, poly 0xA001 |

### CAN and SocketCAN

| Job | Command |
| :--- | :--- |
| Bring up an interface | `sudo ip link set can0 up type can bitrate 250000` |
| State and error counters | `ip -details -statistics link show can0` |
| Watch traffic | `candump -t a can0` |
| Send a frame | `cansend can0 100#01` (ID 0x100, one byte) |
| Generate test traffic | `cangen can0 -I 7FF -L 8 -g 100` |
| Virtual bus for practice | `sudo modprobe vcan && sudo ip link add dev vcan0 type vcan && sudo ip link set vcan0 up` |
| MCP2515 overlay (Pi) | `dtoverlay=mcp2515-can0,oscillator=<crystal Hz>,interrupt=<GPIO>` in `/boot/firmware/config.txt` |

### First checks when it doesn't work (Section 33)

| Symptom | Check first |
| :--- | :--- |
| Random resets, "brownout" | Supply current, wire gauge, bulk capacitor |
| Upload fails | USB cable (data, not charge-only), port, board selection, BOOT button |
| I2C device not found | Power, GND, SDA/SCL swap, pull-ups, address |
| Garbage on UART | Baud rate, common ground, voltage level |
| Modbus timeout | A/B swap, baud and parity, address, DE timing |
| CAN silent or errors | Second node present, same bit rate, 60 Ω termination |
| Zigbee device drops | Routers in the mesh, coordinator on a USB extension, channel vs Wi-Fi |
| MQTT won't connect | Broker IP, credentials, ACL, unique client ID |

## Appendix B: The "Pro Enough" Glossary

### 0–9
- **1N4148 / 1N5819:** A small signal diode / a Schottky diode, common as flyback diodes.
- **2N2222 / 2N7000 / BSS138:** Common small NPN transistor / small N-channel MOSFETs.
- **74AHCT125:** A 5 V buffer chip that accepts 3.3 V inputs as high; handy for fast one-way level shifting.

### A
- **A/B lines:** The two wires of an RS-485 pair; vendors disagree on which is which.
- **ACK (Acknowledge):** A receiver's signal that it got a byte or frame (I2C ACK bit, CAN ACK slot).
- **ACL (Access Control List):** Rules saying which user may read or write which resources; here, which MQTT topics.
- **ADC (Analog-to-Digital Converter):** Circuit that measures a voltage and returns a number.
- **ADS1115 / HX711:** External 16-bit ADC / 24-bit load-cell ADC chips.
- **AO3400:** A small N-channel MOSFET specified for 2.5 V gate drive.
- **Arbitration:** How CAN decides which of several simultaneous transmitters wins: the lowest ID.
- **Arduino:** An open-source hardware and software platform for microcontrollers, and the company behind it (which agreed in 2025 to be acquired by Qualcomm).
- **Arduino App Lab:** Arduino's newer development environment for boards like the UNO Q that combine Linux and a microcontroller.
- **arduino-cli:** The command-line version of the Arduino toolchain.
- **Arduino IDE 2:** Arduino's desktop editor, compiler and uploader.
- **Arduino UNO (R3, R4, Q):** Arduino's flagship board family: AVR (R3), Renesas Arm (R4), Qualcomm Linux plus STM32 (Q).
- **AVR:** The 8-bit microcontroller family (e.g. ATmega328P) behind classic Arduinos.

### B
- **Baud rate:** Symbols (here, bits) per second on a serial line.
- **Biasing (fail-safe):** Resistors that hold an idle RS-485 bus in a defined state.
- **Bit stuffing:** CAN's insertion of an opposite bit after five identical bits, for synchronization.
- **BJT (Bipolar Junction Transistor):** A current-controlled transistor (NPN or PNP).
- **BLE (Bluetooth Low Energy):** Low-power short-range radio protocol for phones and wearables.
- **BME280:** A popular temperature, humidity and pressure sensor with I2C and SPI.
- **BOM (Bill of Materials):** The list of parts needed to build a board.
- **Border router:** A device connecting a Thread mesh to an IP network.
- **Bosch:** The German company that developed CAN in the 1980s.
- **Breadboard:** A solderless board for prototyping circuits.
- **Broker:** The MQTT server that receives and distributes messages (e.g. Mosquitto).
- **Brownout:** A supply voltage dip below what a chip needs; a brownout detector resets the chip cleanly.
- **Buck / boost converter:** Switching regulators that step voltage down / up efficiently.
- **Bus-off:** CAN error state in which a node has disconnected itself after too many errors.

### C
- **CAN (Controller Area Network):** A robust differential bus with priority-based arbitration, used in vehicles and machines.
- **CAN FD (Flexible Data rate):** CAN variant with up to 64 data bytes and a faster data phase.
- **CAN_H / CAN_L:** The two wires of a CAN bus.
- **CANopen:** A higher-layer protocol on CAN for industrial automation.
- **can-utils:** Linux command-line tools for SocketCAN (`candump`, `cansend`, `cangen`).
- **CAN XL:** A newer CAN variant with data fields up to 2048 bytes, in ISO 11898-1:2024.
- **Capacitor:** A component that stores charge; used for decoupling, filtering and timing.
- **CH340 / CP210x:** Common USB-to-serial bridge chips on dev boards.
- **CircuitPython:** Adafruit's beginner-friendly fork of MicroPython.
- **Common mode:** The average voltage of a differential pair relative to ground.
- **Conformal coating:** A thin protective lacquer sprayed on circuit boards against moisture and corrosion.
- **Coordinator:** The device that forms and manages a Zigbee network.
- **COPI / CIPO:** SPI data lines: controller out peripheral in, controller in peripheral out (formerly MOSI/MISO).
- **Cortex-M4 / M33 / A76:** Arm CPU cores: microcontroller cores (M) and an application core (A).
- **CRC (Cyclic Redundancy Check):** A checksum that detects transmission errors (CRC-16 in Modbus, CRC-15 in CAN).
- **CSA (Connectivity Standards Alliance):** The body behind Zigbee and Matter.
- **CS (Chip Select):** SPI line that selects which device is listening.
- **Current:** The flow of charge, in amps.
- **Cyber Resilience Act (CRA):** EU regulation setting security requirements for products with digital elements.

### D
- **Datasheet:** A component manufacturer's specification document.
- **Debian Trixie:** Debian 13, the base of current Raspberry Pi OS.
- **Debouncing:** Filtering out the rapid false transitions of a mechanical switch.
- **Decoupling capacitor:** A small capacitor at a chip's power pin that supplies fast current spikes.
- **Deep sleep:** A low-power state with CPU and radio off; waking is effectively a reset.
- **DE / /RE (Driver Enable / Receiver Enable):** RS-485 transceiver pins that switch between talking and listening.
- **DHCP (Dynamic Host Configuration Protocol):** How devices get IP addresses automatically.
- **Differential signaling:** Sending a signal as the voltage difference between two wires to reject noise.
- **Diode:** A component that lets current flow one way.
- **DLC (Data Length Code):** The CAN field giving the number of data bytes.
- **DMM (Digital Multimeter):** Instrument for measuring voltage, current and resistance.
- **Docker:** A container platform, one way to run Home Assistant or Zigbee2MQTT.
- **Dominant / recessive:** CAN bus states for logic 0 (driven) and 1 (idle); dominant wins.
- **Drive strength:** How much current a GPIO output can source or sink.
- **DS18B20:** A common digital temperature sensor, often sold in waterproof probes.
- **Duty cycle:** Fraction of time a PWM signal is high.

### E
- **E12 series:** The standard set of 12 resistor values per decade.
- **eFuse:** One-time-programmable bits in a chip, used for security settings and keys.
- **Embedded system:** A computer built into a device to do a dedicated job.
- **End device:** A Zigbee device that doesn't route and may sleep; it talks through a parent.
- **ERC / DRC (Electrical / Design Rules Check):** KiCad's automatic checks of the schematic and the board layout.
- **Errata:** A manufacturer's list of known silicon bugs and workarounds.
- **ESD (Electrostatic Discharge):** A static spark that can damage electronics.
- **ESP32 (and C3, C5, C6, H2, S3, P4):** Espressif's family of Wi-Fi/Bluetooth (and, on C6/H2, 802.15.4) microcontrollers.
- **ESP-IDF (Espressif IoT Development Framework):** Espressif's native C framework for ESP32 chips.
- **Espressif:** The Chinese chip company behind the ESP32 family.
- **esptool:** Espressif's tool for flashing ESP chips.
- **Exception (Modbus):** An error reply from a Modbus server, with the function code's top bit set.
- **External converter:** A Zigbee2MQTT plug-in file describing a device it doesn't support natively.

### F
- **FCC Part 15:** US rules for unlicensed radio devices.
- **Flash encryption:** Encrypting firmware in external flash so it can't be read off a stolen device.
- **FlowFuse Dashboard:** The current dashboard node set for Node-RED (`@flowfuse/node-red-dashboard`).
- **Flyback diode:** A diode across an inductive load that absorbs the voltage spike at switch-off.
- **Footprint:** The copper pad pattern on a PCB for a given component package.
- **Forward voltage ($V_F$):** The roughly fixed voltage across a conducting diode or LED.
- **FQBN (Fully Qualified Board Name):** arduino-cli's `vendor:arch:board[:options]` identifier.
- **FreeRTOS:** A small real-time operating system, used inside the ESP32's frameworks.

### G
- **Gateway:** The computer that bridges local devices and buses to the network and to people.
- **Gerber files:** The standard manufacturing files for a PCB.
- **GPIO (General-Purpose Input/Output):** A chip pin your code can read or drive.
- **gpiozero:** Friendly Python GPIO library for the Raspberry Pi.
- **Ground:** The common reference voltage of a circuit.

### H
- **Half-duplex:** Communication in both directions, but only one at a time.
- **HAT (Hardware Attached on Top):** An add-on board for the Raspberry Pi's 40-pin header.
- **H-bridge:** A four-switch circuit that drives a DC motor in both directions.
- **Heartbeat:** A periodic "still alive" message; its absence triggers a failsafe.
- **Holding register:** A read/write 16-bit Modbus value.
- **Home Assistant:** Open-source home automation platform with dashboards and automations.
- **HTTP / HTTPS:** The web's protocol, unencrypted / encrypted with TLS.
- **httpUpdate:** The Arduino-ESP32 library for pulling firmware over HTTP(S).

### I
- **I2C (Inter-Integrated Circuit):** Two-wire addressed bus (SDA, SCL) for on-board peripherals.
- **ICD (Interface Control Document):** A written description of an interface: IDs, byte layouts, units, rates.
- **IEEE 802.15.4:** The low-power radio standard under Zigbee and Thread.
- **Inductor:** A coil that resists changes in current; motors, relays and solenoids behave like one.
- **Input register:** A read-only 16-bit Modbus value.
- **Install code:** A per-device secret used for more secure Zigbee joining.
- **Interrupt / ISR (Interrupt Service Routine):** A hardware event that pauses the main program to run a short handler.
- **IP rating:** Ingress Protection code for dust and water resistance (e.g. IP65).
- **IRLZ44N / IRF540N:** Common power MOSFETs: a logic-level one and a standard (10 V gate) one.
- **ISM band:** Radio bands open to unlicensed industrial, scientific and medical use, like 2.4 GHz.
- **ISO 11898:** The international CAN standard (part 1: data link, part 2: high-speed physical layer).
- **Isolation (galvanic):** Passing signals across a barrier with no direct electrical connection.

### J
- **J1939:** SAE's CAN-based protocol for trucks and agricultural and construction machines.
- **JSON (JavaScript Object Notation):** A text format for structured data, used for MQTT payloads here.

### K
- **KiCad:** Free, open-source schematic and PCB design suite.

### L
- **Last will and testament (LWT):** A message the MQTT broker publishes when a client disconnects unexpectedly.
- **LDO (Low-Dropout regulator):** A linear regulator that works with a small input-output difference.
- **LEDC:** The ESP32's PWM peripheral (LED control).
- **LED (Light-Emitting Diode):** A diode that emits light; always needs current limiting.
- **Level shifter:** A circuit that translates logic levels between, e.g., 3.3 V and 5 V.
- **lgpio:** Low-level GPIO library for Raspberry Pi; gpiozero's default backend on the Pi 5.
- **libgpiod:** Linux GPIO character-device library and tools.
- **LiPo / Li-ion / LiFePO4:** Lithium battery chemistries; LiPo and Li-ion need protection circuits.
- **Logic analyzer:** An instrument that records many digital signals over time and decodes protocols.
- **LoRa / LoRaWAN:** Long-range, low-data-rate radio and its network protocol.
- **LSB (Least Significant Bit):** The smallest step an ADC can resolve; also the lowest bit of a number.

### M
- **Matter:** A smart-home application standard running over Thread, Wi-Fi or Ethernet.
- **MAX485 / MAX3485:** Common 5 V / 3.3 V RS-485 transceiver chips.
- **MCP2515:** SPI-connected standalone CAN controller, common on Raspberry Pi add-ons.
- **MCU (Microcontroller Unit):** A single chip with CPU, memory and peripherals.
- **menuconfig:** ESP-IDF's text menu for project configuration.
- **Mesh network:** A network where devices relay messages for each other.
- **MicroPython:** A lean Python 3 implementation for microcontrollers.
- **Modbus RTU / TCP:** A simple client/server industrial protocol, in binary serial (RTU) or Ethernet (TCP) form.
- **Modicon:** The company that created Modbus in 1979.
- **MOSFET:** A voltage-controlled transistor used as a switch; "logic-level" ones switch fully from 3.3–5 V gates.
- **Mosquitto:** The Eclipse open-source MQTT broker.
- **mpremote:** MicroPython's command-line tool for file transfer and REPL.
- **MQTT:** Lightweight publish/subscribe messaging protocol for IoT.

### N
- **Net label:** A name on a schematic wire; same name means connected.
- **Node.js:** A JavaScript runtime; Zigbee2MQTT and Node-RED run on it.
- **Node-RED:** A flow-based visual programming tool, popular for IoT glue logic.
- **Non-blocking code:** Code that never waits, checking time and state instead of calling delay.
- **NVMe:** A fast SSD interface; the Pi 5 supports it through an M.2 add-on board.

### O
- **OBD-II:** The standard diagnostic port and protocol set on cars.
- **Ohm's law:** $V = IR$.
- **Open-drain (open-collector):** An output that can only pull low; a pull-up provides the high.
- **Oscilloscope:** An instrument that plots voltage against time.
- **OTA (Over-The-Air) update:** Installing new firmware over the network.

### P
- **Parent (Zigbee):** The router that holds messages for a sleepy end device.
- **PCB (Printed Circuit Board):** A board with copper traces connecting components.
- **Perfboard / stripboard:** Prototype boards for soldered, permanent circuits.
- **Permit join:** A Zigbee coordinator mode that lets new devices join for a limited time.
- **PIO (Programmable I/O):** Small state machines on RP2040/RP2350 chips that implement custom digital protocols.
- **Pi (Raspberry Pi 5, Pico 2):** Raspberry Pi's single-board computers and microcontroller boards.
- **PlatformIO / pioarduino:** A build system and package manager for embedded projects, and the community fork carrying current Arduino-ESP32 cores.
- **PLC (Programmable Logic Controller):** An industrial controller, the traditional home of Modbus.
- **PSTI:** The UK's Product Security and Telecommunications Infrastructure regime for connectable products.
- **Pull-up / pull-down resistor:** A resistor holding a line high / low when nothing drives it.
- **PulseView / sigrok:** Open-source logic analyzer software and its underlying project.
- **PWM (Pulse-Width Modulation):** Switching a signal fast and varying the on-time to control average power.
- **pymodbus / python-can / paho-mqtt / pyserial:** Python libraries for Modbus, CAN, MQTT and serial ports.

### Q
- **QoS (Quality of Service):** MQTT delivery guarantee level: 0, 1 or 2.
- **Qualcomm:** The chip company that agreed to acquire Arduino in 2025.

### R
- **Radiation shield:** A ventilated, shaded housing for an air temperature sensor.
- **Raspberry Pi Imager:** The official tool for writing Raspberry Pi OS to a card or SSD.
- **Raspberry Pi OS:** The Debian-based Linux distribution for Raspberry Pi.
- **raspi-config:** Raspberry Pi OS's configuration tool.
- **Regulator:** A circuit that provides a steady output voltage.
- **Relay:** An electrically operated switch, often isolating high-power circuits.
- **REPL (Read-Eval-Print Loop):** An interactive prompt, e.g. MicroPython's.
- **Resistor:** A component that limits current; sized with Ohm's law.
- **Retained message:** An MQTT message the broker stores and gives to new subscribers.
- **RISC-V:** An open instruction set used by many newer ESP32 chips and the RP2350.
- **Router (Zigbee):** An always-on Zigbee device that relays messages.
- **RP1:** The Raspberry Pi 5's I/O chip that hosts its GPIO.
- **RP2040 / RP2350:** Raspberry Pi's microcontroller chips (Pico, Pico 2).
- **RS-232:** An older single-ended serial standard using ±3 to ±15 V levels.
- **RS-485 (TIA-485-A):** A differential, multi-drop serial bus standard for long cables.
- **RSSI (Received Signal Strength Indicator):** Radio signal strength, in dBm for Wi-Fi.
- **RTC (Real-Time Clock) memory:** ESP32 memory that survives deep sleep.
- **RTOS (Real-Time Operating System):** An OS that schedules tasks with predictable timing.

### S
- **Sample point:** Where in a CAN bit the controller reads the bus level.
- **SBC (Single-Board Computer):** A complete computer on one board, like a Raspberry Pi.
- **Schematic:** A diagram of a circuit's components and connections.
- **Schmitt trigger:** An input with hysteresis that turns slow or noisy edges into clean transitions.
- **Schottky diode:** A fast diode with a low forward voltage.
- **Secure boot:** Hardware verification that only signed firmware runs.
- **Short circuit:** An unintended low-resistance path, usually between power and ground.
- **SHT31 / SHT4x:** Popular I2C temperature and humidity sensors.
- **Silicon Labs EFR32 / TI CC2652, CC1352:** Chip families used in Zigbee coordinator sticks.
- **Sketch:** An Arduino program, with `setup()` and `loop()`.
- **SN65HVD230:** A popular 3.3 V CAN transceiver.
- **SocketCAN:** Linux's treatment of CAN interfaces as network interfaces.
- **SPI (Serial Peripheral Interface):** A fast, clocked bus with chip-select lines.
- **SSH (Secure Shell):** Encrypted remote login.
- **SSID:** A Wi-Fi network's name.
- **STM32:** STMicroelectronics' popular Arm microcontroller family.
- **Strapping pin:** An ESP32 pin whose level at reset selects a boot option.
- **Stub:** A branch off a main bus cable; keep them short.
- **Suzi:** The CSA's brand for sub-GHz, long-range Zigbee.
- **systemd:** The Linux service manager.

### T
- **Task watchdog:** The ESP32 watchdog that resets the chip when a watched task stops checking in.
- **TCP (Transmission Control Protocol):** The reliable network transport under MQTT and HTTP.
- **Termination:** Resistors at cable ends matching its impedance to prevent reflections (120 Ω for RS-485 and CAN).
- **Thonny:** A beginner-friendly Python editor with MicroPython support.
- **Thread:** An IPv6-based mesh protocol on 802.15.4.
- **Time quantum (tq):** The smallest time unit in CAN bit timing.
- **TJA1050 / MCP2551:** 5 V CAN transceivers.
- **TLS (Transport Layer Security):** Encryption for network connections (HTTPS, MQTT on 8883).
- **TMP36:** An analog temperature sensor (10 mV per °C, 500 mV offset).
- **Topic:** An MQTT message address like `greenhouse/climate-1/climate`.
- **TP4056:** A common single-cell lithium charger chip.
- **Transceiver:** A chip converting logic levels to a bus's electrical levels (RS-485, CAN).
- **Transistor:** A semiconductor switch or amplifier (BJT or MOSFET).
- **Trust center:** The Zigbee device (usually the coordinator) that manages network keys.
- **TVS (Transient Voltage Suppressor) diode:** A diode that clamps ESD and surge spikes.
- **TWAI (Two-Wire Automotive Interface):** Espressif's name for its CAN controller.
- **TXB0108:** An auto-direction level translator chip.

### U
- **UART (Universal Asynchronous Receiver-Transmitter):** Clockless serial hardware (TX/RX).
- **umqtt.simple:** A small MQTT client library for MicroPython.
- **unattended-upgrades:** Debian's automatic security update service.
- **Unit load:** RS-485's measure of how much a device loads the bus; a standard bus allows 32.
- **USB-C:** The reversible USB connector; the Pi 5 is powered through it.
- **uv:** A fast Python package and project manager.

### V
- **vcan:** Linux's virtual CAN interface for testing without hardware.
- **$V_{IH}$ / $V_{IL}$:** The input voltages a chip guarantees to read as high / low.
- **Virtual environment (venv):** An isolated Python package set for one project.
- **VLAN (Virtual LAN):** A separate logical network on shared switches and access points.
- **Volatile:** C/C++ keyword telling the compiler a variable can change unexpectedly (e.g. in an ISR).
- **Voltage:** Electrical "pressure," in volts.
- **VPN (Virtual Private Network):** An encrypted tunnel into your network, e.g. WireGuard.

### W
- **Watchdog timer:** Hardware that resets a chip unless software checks in regularly.
- **Wi-Fi channel overlap:** 2.4 GHz Wi-Fi channels are ~22 MHz wide and overlap Zigbee channels.
- **WireGuard / Tailscale:** A modern VPN protocol / a service built on it.
- **Wokwi:** An online simulator for Arduino, ESP32 and Pico projects.
- **WS2812:** A common addressable RGB LED.

### X
- **Xtensa:** The CPU architecture of the classic ESP32 and ESP32-S3.

### Y
- **YAML:** A human-readable configuration file format.

### Z
- **ZCL (Zigbee Cluster Library):** Zigbee's catalog of standard device behaviors.
- **Zephyr:** An open-source RTOS widely used in industry.
- **ZHA (Zigbee Home Automation):** Home Assistant's built-in Zigbee integration.
- **Zigbee2MQTT:** Open-source bridge from Zigbee devices to MQTT.
- **Zigbee (3.0, 4.0):** A low-power mesh networking standard on 802.15.4.

## Appendix C: Where to Learn More

### Books
- ***Make: Electronics*** (Charles Platt, Make Community): learn electronics by building, one experiment at a time.
- ***Practical Electronics for Inventors*** (Paul Scherz and Simon Monk, McGraw Hill): the friendly, broad reference.
- ***The Art of Electronics*** (Paul Horowitz and Winfield Hill, Cambridge): the deep bench reference for when you're ready.
- ***Making Embedded Systems*** (Elecia White, O'Reilly): how professional firmware is designed, with humor.
- ***Arduino Cookbook*** (Michael Margolis, Brian Jepson and Nicholas Robert Weldin, O'Reilly): recipes for nearly every sensor and actuator.
- ***Exploring Raspberry Pi*** (Derek Molloy, Wiley): the Pi as an embedded Linux platform, interfacing in depth.
- ***Programming the Raspberry Pi Pico/W in MicroPython*** (Simon Monk, McGraw Hill): short and practical.
- ***A Comprehensible Guide to Controller Area Network*** (Wilfried Voss, Copperhill): CAN explained thoroughly.

### Official docs and specifications
- **Espressif documentation** (docs.espressif.com): ESP-IDF, the Arduino-ESP32 core, chip datasheets and technical reference manuals, security guides.
- **Arduino docs** (docs.arduino.cc): IDE 2, arduino-cli and language reference.
- **Raspberry Pi documentation** (raspberrypi.com/documentation): OS setup, GPIO, the Pico, config.txt overlays.
- **MicroPython docs** (docs.micropython.org): per-port quick references for ESP32 and RP2.
- **gpiozero docs** (gpiozero.readthedocs.io): recipes for every device class.
- **Modbus Organization** (modbus.org): the free Modbus Application Protocol and Modbus over Serial Line specifications.
- **NXP UM10204, the I2C-bus specification:** the source for timing and pull-up rules.
- **Texas Instruments and Analog Devices application notes on RS-485 and CAN:** practical termination, biasing and protection guidance.
- **Linux kernel SocketCAN documentation** (docs.kernel.org, networking/can): how CAN works in Linux.
- **Zigbee2MQTT docs** (zigbee2mqtt.io): adapters, supported devices, external converters.
- **Home Assistant docs** (home-assistant.io): installation, MQTT integration, automations.
- **Mosquitto docs** (mosquitto.org): configuration, authentication and ACLs.
- **KiCad docs** (kicad.org): getting started tutorial and reference manuals.

### YouTube channels
- **Andreas Spiess:** ESP32, LoRa, power measurement, IoT, explained carefully.
- **GreatScott!:** electronics fundamentals through fun builds.
- **EEVblog:** test equipment, teardowns and hard-won engineering lessons.
- **Phil's Lab:** PCB design and KiCad, from schematic to working board.
- **DroneBot Workshop:** long, clear tutorials on Arduino, ESP32 and Pi modules.
- **Ben Eater:** how computers and serial protocols work at the wire level.

### Communities
- **Arduino Forum** and **ESP32 Forum** (esp32.com): where the core developers and experienced users answer.
- **Raspberry Pi Forums:** official and very active.
- **r/embedded, r/esp32, r/raspberry_pi:** good for "is this a sane approach?" questions.
- **Home Assistant Community** and **Zigbee2MQTT GitHub discussions:** for the gateway side.
- **KiCad Forum:** helpful with first-board questions.

### Hands-on practice
- **Wokwi** (wokwi.com): simulate Arduino, ESP32 and Pico circuits in a browser, including Wi-Fi and many sensors.
- **Tinkercad Circuits:** beginner-friendly Arduino simulation.
- **Linux vcan + can-utils:** a free CAN lab on any Linux machine (Section 23).
- **This guide's `code/` folder:** every script runs without hardware in demo or self-test mode where possible.

### Sibling Pro Enough guides
- **The "Pro Enough" Guide to Lasers, Sonar & Sensing Devices:** sensors, measurement, noise and calibration.
- **The "Pro Enough" Guide to IP Networking:** Wi-Fi, VLANs, TCP and the network under MQTT.
- **The "Pro Enough" New User's Guide to Linux** and **Guide to System Administration:** running the Pi gateway well.
- **The "Pro Enough" Guide to C** and **Guide to Rust:** the languages of serious firmware.
- **The "Pro Enough" Cybersecurity Primer:** threat models, passwords and keeping devices safe.
- **The "Pro Enough" Guide to Git & GitHub:** version control for firmware and configs.

## Appendix D: Answers to the Try It Yourself Problems

By section number. Open-ended exercises are omitted. The calculations can be checked with `python3 code/pi/calcs.py`.

- **Section 2.** (a) An ESP32 (classic or C3): Wi-Fi, cheap, sleeps between presses. (b) A Raspberry Pi 5: image recognition needs a real computer (an ESP32-S3 can capture images but not do this comfortably). (c) An Arduino UNO R4 (or R3): 5 V logic matches 5 V LED strips and club kits.
- **Section 5.** (a) $(5 - 3.0)/0.004 = 500\ \Omega$; use 470 Ω (about 4.3 mA) or 560 Ω (about 3.6 mA). (b) $(3.3 - 2.2)/0.002 = 550\ \Omega$; use 560 Ω.
- **Section 6.** With $R_1$ = 10 kΩ: 15 kΩ gives 3.00 V, 18 kΩ gives 3.21 V, 20 kΩ gives 3.33 V. With three 10 kΩ resistors: one on top, two in series (20 kΩ) on the bottom: $5 \times 20/30 = 3.33$ V.
- **Section 8.** LDO: $(12 - 3.3) \times 0.080 = 0.70$ W of heat, and 0.96 W drawn from the 12 V supply. Buck at 90%: output 0.264 W, input about 0.29 W, losing only about 0.03 W. The buck is far better: a third of the input power and almost no heat.
- **Section 9.** The IRLZ44N is a logic-level part with $R_{DS(on)}$ specified at gate voltages of 4–5 V (tens of milliohms); the IRF540N is specified only at 10 V and isn't suitable for direct 3.3 V drive. Neither is specified at 3.3 V, so at 3.3 V both are outside their guaranteed table. Small parts such as the AO3400-class are specified at $V_{GS}$ = 2.5 V and switch fully from a 3.3 V GPIO.
- **Section 16.** (a) $5/1024 \approx 4.9$ mV (4.88 mV). (b) Keep the ratio below about 0.2: 100 kΩ over 22 kΩ gives $14.4 \times 22/122 \approx 2.60$ V at the pin and draws $14.4/122\ \text{k}\Omega \approx 118\ \mu$A. (47 kΩ over 10 kΩ also works: 2.53 V, about 250 µA.) Add 100 nF from the pin to ground for the ADC.
- **Section 17.** (a) 10 bits / 115,200 ≈ 86.8 µs. (b) $R_{max} = 300\ \text{ns}/(0.8473 \times 100\ \text{pF}) \approx 3.5\ \text{k}\Omega$, so use 3.3 kΩ or less (and at least about 1 kΩ for a 3 mA sink at 0.4 V).
- **Section 18.** Average $= (90 \times 1.2 + 0.025 \times 598.8)/600 \approx 0.205$ mA, so about 528 days. Halving awake time: 0.115 mA, about 940 days. Halving sleep current: 0.192 mA, about 560 days. Awake time wins by far.
- **Section 19.** (a) 60 Ω; with a third terminator, 40 Ω. (b) $5 \times 60/(680 + 60 + 680) \approx 0.21$ V = 211 mV: just above the 200 mV threshold, with little margin. Smaller bias resistors (560 Ω gives about 254 mV) or a transceiver with built-in fail-safe receivers add margin.
- **Section 20.** Request: `07 04 00 10 00 02 70 68`. Request 8 bytes plus reply 9 bytes (address, function, byte count, 4 data bytes, 2 CRC) = 17 characters × 1.146 ms ≈ 19.5 ms.
- **Section 21.** Channel 11 is at 2405 MHz (overlaps Wi-Fi 1), 15 at 2425 MHz (just above Wi-Fi 1), 20 at 2450 MHz (between Wi-Fi 6 and 11), 25 at 2475 MHz and 26 at 2480 MHz (above Wi-Fi 11). With Wi-Fi on 1, 6 and 11, channels 15, 20, 25 and 26 sit in the gaps; many people pick 15, 20 or 25, since some devices transmit at reduced power on 26.
- **Section 22.** (a) 2 µs. (b) $250{,}000/(111 \times 1.2) \approx 1{,}877$ frames per second (a fully loaded bus; real designs stay well below). (c) Prescaler 40 with 16 tq per bit (1 + 13 + 2) gives an 87.5% sample point.
- **Section 23.** `01 03 52 00`: pump on, flow 0x0352 = 850 mL/min, no faults.
- **Section 26.** Every minute: $(80 \times 2 + 0.015 \times 58)/60 \approx 2.68$ mA, about 31 days on 2,000 mAh. Greenhouse temperature changes over minutes, so 5 minutes (about 150 days) is a sensible choice; alert thresholds are unaffected.
- **Section 27.** Connect only the new probe, write its new address (2) to the address register using its documented function (often 0x06), power-cycle if the manual says so, and confirm it answers at address 2 and not at 1. With both probes on the bus at address 1, both would answer the same request and collide, and a write to address 1 would change both.
