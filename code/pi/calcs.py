#!/usr/bin/env python3
"""Check the calculation answers in Appendix D. Run: python3 calcs.py
Pro Enough Guide to Embedded Electronics.
"""
import math

E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]


def nearest_e12(r: float) -> float:
    decade = 10 ** math.floor(math.log10(r))
    cands = [v * decade for v in E12] + [10 * decade]
    return min(cands, key=lambda c: abs(c - r))


print("§5 LED resistors")
for name, vs, vf, i in [("blue on 5 V @ 4 mA", 5.0, 3.0, 0.004),
                        ("green on 3.3 V @ 2 mA", 3.3, 2.2, 0.002)]:
    r = (vs - vf) / i
    print(f"  {name}: {r:.0f} ohm -> E12 {nearest_e12(r):.0f} ohm")

print("§6 divider with R1 = 10k")
for r2 in (15e3, 18e3, 20e3, 22e3):
    print(f"  R2 = {r2/1e3:.0f}k -> {5 * r2 / (10e3 + r2):.2f} V")

print("§8 LDO vs buck")
p_ldo = (12 - 3.3) * 0.080
p_out = 3.3 * 0.080
print(f"  LDO burns {p_ldo:.3f} W; buck input {p_out/0.9:.3f} W "
      f"(loss {p_out/0.9 - p_out:.3f} W); LDO input {12*0.080:.2f} W")

print("§16 ADC and divider")
lsb = 3.3 / 4096
print(f"  12-bit LSB at 3.3 V: {lsb*1e3:.3f} mV")
v_batt, r1, r2 = 4.2, 100e3, 100e3
print(f"  4.2 V through 100k/100k -> {v_batt*r2/(r1+r2):.2f} V; "
      f"divider current {v_batt/(r1+r2)*1e6:.0f} uA")
print(f"  PWM 25 kHz at 80 MHz clock -> max resolution {math.floor(math.log2(80e6/25e3))} bits")

print("§17 I2C pull-up limits (VDD 3.3 V, VOL 0.4 V, 3 mA sink)")
rmin = (3.3 - 0.4) / 0.003
for mode, tr in [("standard 100 kHz", 1000e-9), ("fast 400 kHz", 300e-9)]:
    for cb in (100e-12, 200e-12):
        rmax = tr / (0.8473 * cb)
        print(f"  {mode}, Cb {cb*1e12:.0f} pF: Rp {rmin:.0f} .. {rmax:.0f} ohm")
print(f"  UART 115200 8N1 byte time: {10/115200*1e6:.1f} us")

print("§18 battery life, 2000 mAh")
active_ma, active_s, sleep_ua, period_s = 80, 2.0, 15, 300
avg_ma = (active_ma * active_s + sleep_ua / 1000 * (period_s - active_s)) / period_s
print(f"  average {avg_ma:.3f} mA -> {2000/avg_ma/24:.0f} days (ideal)")
avg2 = (active_ma * active_s + sleep_ua / 1000 * (60 - active_s)) / 60
print(f"  every 60 s: average {avg2:.3f} mA -> {2000/avg2/24:.0f} days")

print("§19 RS-485")
print(f"  two 120 ohm terminators in parallel: {1/(1/120+1/120):.0f} ohm")
print(f"  a 1/8 unit-load transceiver: {32*8} devices (unit-load arithmetic only)")
r_term = 60.0
for rb in (560, 680, 1000):
    vab = 5.0 * r_term / (rb + r_term + rb)
    print(f"  5 V bias, {rb} ohm pull-up/down, 60 ohm bus: idle A-B = {vab*1e3:.0f} mV")

print("§20 Modbus at 9600 baud (11-bit RTU chars: 8E1 or 8N2)")
c = 11 / 9600
print(f"  char {c*1e3:.3f} ms, 3.5 chars {3.5*c*1e3:.2f} ms; "
      f"request+reply for 3 registers = {(8 + 11) * c * 1e3:.1f} ms on the wire")

print("§22 CAN")
for rate in (125e3, 250e3, 500e3, 1e6):
    print(f"  {rate/1e3:.0f} kbit/s: bit {1e6/rate:.1f} us")
bits = 1 + 11 + 1 + 1 + 1 + 4 + 64 + 15 + 1 + 1 + 1 + 7 + 3  # no stuffing
print(f"  standard frame, 8 data bytes: {bits} bits unstuffed; "
      f"at 250 kbit/s {bits/250e3*1e6:.0f} us; ~{250e3/(bits*1.2):.0f} frames/s with ~20% stuffing")
print(f"  0x100 vs 0x120: first differing bit is the {11 - (0x100 ^ 0x120).bit_length() + 1}th ID bit; "
      f"lower ID {min(0x100, 0x120):#x} wins")
