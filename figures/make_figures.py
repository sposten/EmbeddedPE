"""Rebuild every SVG figure in the Pro Enough Guide to Embedded Electronics.

    uv run --no-project --with numpy --with matplotlib python figures/make_figures.py

All figures are original, generic drawings (no vendor pinouts or traced images).
"""
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = Path(__file__).resolve().parent
BLUE, RED, GREEN, INK, GRAY, ORANGE = "#2563eb", "#dc2626", "#16a34a", "#0f172a", "#94a3b8", "#ea580c"
plt.rcParams.update({
    "svg.fonttype": "none", "font.size": 10, "axes.edgecolor": INK,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "mathtext.default": "regular",
    "figure.facecolor": "white", "axes.facecolor": "white",
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
})


def save(fig, name):
    fig.savefig(HERE / name, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def canvas(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


# ---------- schematic helpers ----------
def wire(ax, pts, c=INK, lw=1.6):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, solid_capstyle="round")


def dot(ax, x, y, c=INK):
    ax.plot([x], [y], "o", color=c, ms=4.5)


def resistor_v(ax, x, y0, y1, label=None, side="right"):
    """Vertical zigzag resistor from y0 (bottom) to y1 (top)."""
    n, amp = 6, 0.12
    lead = (y1 - y0) * 0.2
    ys = np.linspace(y0 + lead, y1 - lead, 2 * n + 1)
    xs = [x] + [x + (amp if i % 2 else -amp) for i in range(1, 2 * n)] + [x]
    wire(ax, [(x, y0), (x, y0 + lead)])
    ax.plot(xs, ys, color=INK, lw=1.6)
    wire(ax, [(x, y1 - lead), (x, y1)])
    if label:
        dx = 0.22 if side == "right" else -0.22
        ax.text(x + dx, (y0 + y1) / 2, label, ha="left" if side == "right" else "right",
                va="center", fontsize=9)


def resistor_h(ax, x0, x1, y, label=None):
    n, amp = 6, 0.12
    lead = (x1 - x0) * 0.2
    xs = np.linspace(x0 + lead, x1 - lead, 2 * n + 1)
    ys = [y] + [y + (amp if i % 2 else -amp) for i in range(1, 2 * n)] + [y]
    wire(ax, [(x0, y), (x0 + lead, y)])
    ax.plot(xs, ys, color=INK, lw=1.6)
    wire(ax, [(x1 - lead, y), (x1, y)])
    if label:
        ax.text((x0 + x1) / 2, y + 0.25, label, ha="center", va="bottom", fontsize=9)


def ground(ax, x, y):
    wire(ax, [(x, y), (x, y - 0.15)])
    for i, w in enumerate((0.25, 0.16, 0.07)):
        ax.plot([x - w, x + w], [y - 0.15 - i * 0.08] * 2, color=INK, lw=1.6)


def rail(ax, x, y, label):
    ax.plot([x - 0.2, x + 0.2], [y, y], color=INK, lw=1.6)
    ax.text(x, y + 0.1, label, ha="center", va="bottom", fontsize=9, color=RED)


def box(ax, x, y, w, h, text, fc="#eff6ff", ec=BLUE, fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fc, ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color=INK)


# ---------- figures ----------
def board_blocks():
    fig, ax = canvas(6.8, 4.0, (-0.4, 14.2), (0, 8))
    box(ax, 4.6, 2.6, 4.2, 2.8, "MCU\n(CPU, RAM, flash,\ntimers, ADC, UART,\nI2C, SPI, radio)",
        fc="#dbeafe", fs=10, bold=True)
    box(ax, 0.3, 5.9, 2.6, 1.2, "USB connector")
    box(ax, 0.3, 3.9, 2.6, 1.3, "USB-to-serial\nbridge (or native USB)")
    box(ax, 0.3, 1.9, 2.6, 1.3, "3.3 V regulator\n(from USB 5 V)", fc="#fef2f2", ec=RED)
    box(ax, 4.9, 6.3, 1.8, 1.0, "Crystal")
    box(ax, 6.9, 6.3, 1.8, 1.0, "Flash chip")
    box(ax, 4.6, 0.5, 2.0, 1.1, "RESET / BOOT\nbuttons")
    box(ax, 6.8, 0.5, 2.0, 1.1, "Onboard LED")
    wire(ax, [(1.6, 5.9), (1.6, 5.2)])
    wire(ax, [(2.9, 4.55), (4.6, 4.55)])
    ax.text(3.75, 4.7, "TX/RX", ha="center", fontsize=8)
    wire(ax, [(2.9, 2.55), (4.6, 3.0)], c=RED)
    ax.text(3.6, 2.4, "3.3 V", ha="center", fontsize=8, color=RED)
    wire(ax, [(0.3, 6.5), (0.15, 6.5), (0.15, 2.55), (0.3, 2.55)], c=RED)
    ax.text(-0.02, 4.2, "5 V", rotation=90, ha="right", va="center", fontsize=8, color=RED)
    wire(ax, [(5.8, 6.3), (5.8, 5.4)])
    wire(ax, [(7.8, 6.3), (7.8, 5.4)])
    wire(ax, [(5.6, 1.6), (5.6, 2.6)])
    wire(ax, [(7.8, 1.6), (7.8, 2.6)])
    groups = [("Power: 3V3, 5V, GND", "#fef2f2", RED), ("GPIO (digital in/out)", "#eff6ff", BLUE),
              ("ADC inputs", "#f0fdf4", GREEN), ("UART  TX / RX", "#fff7ed", ORANGE),
              ("I2C  SDA / SCL", "#fff7ed", ORANGE), ("SPI  SCK / COPI / CIPO / CS", "#fff7ed", ORANGE)]
    for i, (t, fc, ec) in enumerate(groups):
        y = 6.6 - i * 1.15
        box(ax, 10.2, y, 3.9, 0.85, t, fc=fc, ec=ec, fs=8)
        wire(ax, [(8.8, 4.0), (9.6, 4.0), (9.6, y + 0.42), (10.2, y + 0.42)], c=GRAY, lw=1.1)
    ax.text(12.15, 7.65, "Pin headers", ha="center", fontsize=9, fontweight="bold")
    save(fig, "fig_board_blocks.svg")


def divider_levelshift():
    fig, ax = canvas(6.8, 3.6, (0, 14), (0, 7.4))
    # left: divider
    ax.text(2.2, 7.1, "Voltage divider (one-way, 5 V to 3.3 V)", ha="center", fontsize=9,
            fontweight="bold")
    wire(ax, [(0.4, 5.8), (1.6, 5.8)])
    ax.text(0.35, 6.0, "5 V signal", fontsize=9)
    resistor_v(ax, 1.6, 3.8, 5.8, "R1 = 1 kΩ")
    dot(ax, 1.6, 3.8)
    resistor_v(ax, 1.6, 1.6, 3.8, "R2 = 2 kΩ")
    ground(ax, 1.6, 1.6)
    wire(ax, [(1.6, 3.8), (3.4, 3.8)])
    ax.text(3.45, 3.8, "3.3 V input\n(ESP32, Pi)", va="center", fontsize=9)
    ax.text(2.4, 0.5, r"$V_{out} = 5 \times \frac{2}{1+2} = 3.33$ V", ha="center", fontsize=9)
    # right: MOSFET shifter
    ax.text(10.0, 7.1, "MOSFET level shifter (two-way, e.g. I2C)", ha="center", fontsize=9,
            fontweight="bold")
    xs, xd, y = 8.2, 11.8, 3.2
    rail(ax, 7.0, 6.2, "3.3 V")
    rail(ax, 13.0, 6.2, "5 V")
    resistor_v(ax, 7.0, y, 6.2, "10 kΩ", side="left")
    resistor_v(ax, 13.0, y, 6.2, "10 kΩ")
    wire(ax, [(6.0, y), (xs, y)])
    wire(ax, [(xd, y), (14.0, y)])
    dot(ax, 7.0, y)
    dot(ax, 13.0, y)
    ax.text(6.0, y - 0.35, "LV side\n(3.3 V MCU)", fontsize=8.5, va="top")
    ax.text(14.0, y - 0.35, "HV side\n(5 V device)", fontsize=8.5, va="top", ha="right")
    # mosfet body
    ax.add_patch(Rectangle((9.3, y - 0.05), 1.4, 0.1, color=INK))
    wire(ax, [(xs, y), (9.3, y)])
    wire(ax, [(10.7, y), (xd, y)])
    wire(ax, [(9.3, y + 0.45), (10.7, y + 0.45)], lw=2.2)
    wire(ax, [(10.0, y + 0.45), (10.0, 5.9), (7.0, 5.9)])
    dot(ax, 7.0, 5.9)
    ax.text(10.15, 4.8, "gate to 3.3 V", fontsize=8.5)
    ax.text(9.3, y - 0.35, "S", ha="center", va="top", fontsize=9)
    ax.text(10.7, y - 0.35, "D", ha="center", va="top", fontsize=9)
    ax.text(10.0, 1.9, "N-MOSFET (BSS138 / 2N7000)", ha="center", fontsize=9)
    ax.text(10.0, 0.9, "Either side pulling low pulls the other low;\npull-ups make each side's high.",
            ha="center", fontsize=8.5, color=GRAY)
    save(fig, "fig_divider_levelshift.svg")


def debounce():
    t = np.linspace(0, 15, 3000)
    v = np.full_like(t, 3.3)
    rng = np.random.default_rng(7)
    edges = [2.0, 2.25, 2.4, 2.9, 3.05, 3.6, 3.8, 4.6, 4.75, 5.0]
    state = 3.3
    for i, e in enumerate(edges):
        state = 0.0 if i % 2 == 0 else 3.3
        v[t >= e] = state
    v += rng.normal(0, 0.03, t.size)
    deb = np.where(t >= 10.0, 0.0, 3.3)
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    ax.plot(t, v, color=BLUE, lw=1.3, label="raw pin")
    ax.plot(t, deb - 0.0, color=RED, lw=2.0, ls="--", label="debounced (stable 5 ms)")
    ax.axvspan(2.0, 5.0, color=GRAY, alpha=0.2)
    ax.text(3.5, 1.65, "bounce", ha="center", fontsize=9)
    ax.annotate("", xy=(10.0, 2.6), xytext=(5.0, 2.6),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=0.9))
    ax.text(7.5, 2.75, "5 ms stable", ha="center", fontsize=9)
    ax.set_xlabel("time (ms)")
    ax.set_ylabel("pin voltage (V)")
    ax.set_ylim(-0.4, 3.9)
    ax.legend(loc="lower left", frameon=False, fontsize=9)
    save(fig, "fig_debounce.svg")


def pwm():
    fig, axes = plt.subplots(3, 1, figsize=(6.5, 3.8), sharex=True)
    t = np.linspace(0, 3, 3001)
    for ax, d in zip(axes, (0.25, 0.5, 0.75)):
        sig = np.where((t % 1.0) < d, 3.3, 0.0)
        ax.plot(t, sig, color=BLUE, lw=1.6)
        ax.axhline(3.3 * d, color=RED, ls="--", lw=1.2)
        ax.text(3.05, 3.3 * d, f"avg {3.3*d:.2f} V", va="center", fontsize=9, color=RED)
        ax.set_ylim(-0.3, 3.8)
        ax.set_yticks([0, 3.3])
        ax.set_ylabel(f"{int(d*100)}%", rotation=0, labelpad=18, va="center")
    axes[-1].set_xlabel("time (PWM periods)")
    fig.tight_layout()
    save(fig, "fig_pwm.svg")


def uart_frame():
    bits = [1, 1] + [0] + [(0x41 >> i) & 1 for i in range(8)] + [1, 1, 1]
    labels = ["idle", "", "start"] + [f"D{i}" for i in range(8)] + ["stop", "idle", ""]
    fig, ax = plt.subplots(figsize=(6.6, 2.6))
    x = np.arange(len(bits) + 1)
    ax.step(x, bits + [bits[-1]], where="post", color=BLUE, lw=2)
    for i, (b, lab) in enumerate(zip(bits, labels)):
        if lab:
            ax.text(i + 0.5, 1.25, lab, ha="center", fontsize=8.5)
        if lab.startswith("D"):
            ax.text(i + 0.5, -0.35, str(b), ha="center", fontsize=9, color=RED)
        ax.axvline(i, color=GRAY, lw=0.5, ls=":")
    ax.text(6.5, -0.75, "0x41 = 'A', sent LSB first: 1 0 0 0 0 0 1 0", ha="center", fontsize=9)
    ax.annotate("", xy=(3, 1.6), xytext=(2, 1.6), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(2.5, 1.68, "8.68 µs", ha="center", fontsize=8)
    ax.set_ylim(-1.0, 1.95)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["low", "high"])
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    save(fig, "fig_uart_frame.svg")


def i2c_pullups():
    fig = plt.figure(figsize=(6.8, 3.2))
    ax = fig.add_axes([0.0, 0.0, 0.5, 1.0])
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    rail(ax, 1.0, 5.3, "3.3 V")
    wire(ax, [(1.0, 5.3), (1.0, 5.3), (1.0, 5.3)])
    wire(ax, [(0.6, 5.3), (1.8, 5.3)])
    resistor_v(ax, 0.8, 3.4, 5.3)
    resistor_v(ax, 1.6, 2.4, 5.3)
    ax.text(0.15, 4.4, "Rp", fontsize=9)
    ax.text(1.85, 4.4, "Rp", fontsize=9)
    wire(ax, [(0.8, 3.4), (6.6, 3.4)], c=BLUE)
    wire(ax, [(1.6, 2.4), (6.6, 2.4)], c=GREEN)
    dot(ax, 0.8, 3.4)
    dot(ax, 1.6, 2.4)
    ax.text(6.7, 3.4, "SDA", va="center", fontsize=9, color=BLUE)
    ax.text(6.7, 2.4, "SCL", va="center", fontsize=9, color=GREEN)
    for i, name in enumerate(["Controller\n(MCU)", "Sensor\n0x76", "Display\n0x3C"]):
        x = 2.3 + i * 1.5
        box(ax, x - 0.6, 0.2, 1.25, 1.2, name, fs=8)
        wire(ax, [(x - 0.25, 1.4), (x - 0.25, 3.4)], c=BLUE, lw=1.1)
        wire(ax, [(x + 0.25, 1.4), (x + 0.25, 2.4)], c=GREEN, lw=1.1)
        dot(ax, x - 0.25, 3.4, BLUE)
        dot(ax, x + 0.25, 2.4, GREEN)
    ax2 = fig.add_axes([0.6, 0.18, 0.38, 0.72])
    t = np.linspace(0, 2.5, 500)  # microseconds
    cb = 200e-12
    for r, c in [(1000, GREEN), (4700, BLUE), (10000, RED)]:
        tau = r * cb * 1e6
        ax2.plot(t, 3.3 * (1 - np.exp(-t / tau)), color=c, lw=1.6, label=f"{r/1000:g} kΩ")
    ax2.axhline(0.7 * 3.3, color=GRAY, ls=":", lw=1)
    ax2.text(0.02, 0.7 * 3.3 + 0.08, "0.7 VDD", ha="left", fontsize=8, color=GRAY)
    ax2.axvline(1.25, color=GRAY, ls="--", lw=1)
    ax2.text(1.27, 3.35, "half a 400 kHz clock", fontsize=8, color=GRAY)
    ax2.set_xlabel("time (µs), Cb = 200 pF")
    ax2.set_ylim(-0.1, 3.75)
    ax2.set_ylabel("SCL (V)")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    save(fig, "fig_i2c_pullups.svg")


def sleep_current():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.8, 3.0), gridspec_kw={"width_ratios": [1.5, 1]})
    t = np.linspace(0, 15, 15000)  # minutes
    i = np.full_like(t, 0.015)
    for k in range(3):
        s = k * 5 + 0.5
        on = (t >= s) & (t < s + 2 / 60)
        i[on] = 80
        spikes = on & (np.sin(t * 900) > 0.95)
        i[spikes] = 250
    a1.plot(t, i, color=BLUE, lw=1)
    a1.set_yscale("log")
    a1.set_ylim(0.005, 500)
    a1.set_xlabel("time (minutes)")
    a1.set_ylabel("current (mA, log scale)")
    a1.text(7.5, 0.025, "deep sleep ~15 µA", ha="center", fontsize=8.5)
    a1.text(5.6, 120, "awake 2 s ~80 mA,\nWi-Fi peaks higher", fontsize=8.5)
    periods = np.array([0.5, 1, 2, 5, 10, 15, 30, 60])
    avg = (80 * 2 + 0.015 * (periods * 60 - 2)) / (periods * 60)
    a2.plot(periods, 2000 / avg / 24, "o-", color=RED, lw=1.6, ms=4)
    a2.set_xscale("log")
    a2.set_xlabel("wake interval (minutes)")
    a2.set_ylabel("battery life (days, 2000 mAh)")
    a2.set_xticks([1, 5, 15, 60])
    a2.set_xticklabels(["1", "5", "15", "60"])
    fig.tight_layout()
    save(fig, "fig_sleep_current.svg")


def rs485_bus():
    fig, ax = canvas(6.8, 3.5, (-0.6, 14), (0, 7.0))
    ya, yb, yg = 4.0, 2.7, 1.3
    wire(ax, [(1.6, ya), (12.6, ya)], c=BLUE, lw=2)
    wire(ax, [(1.6, yb), (12.6, yb)], c=GREEN, lw=2)
    wire(ax, [(1.6, yg), (12.6, yg)], c=GRAY, lw=1.4)
    ax.text(12.75, ya, "A", va="center", color=BLUE, fontsize=9)
    ax.text(12.75, yb, "B", va="center", color=GREEN, fontsize=9)
    ax.text(12.75, yg, "GND ref", va="center", color=GRAY, fontsize=9)
    # twist hint
    for x in np.arange(4.2, 5.8, 0.4):
        ax.plot([x, x + 0.25], [ya - 0.05, yb + 0.05], color=GRAY, lw=0.6)
    ax.text(5.0, (ya + yb) / 2, "twisted pair", ha="center", va="center", fontsize=8,
            color=GRAY, bbox=dict(fc="white", ec="none", pad=0.5))
    for xt in (1.6, 12.6):
        resistor_v(ax, xt, yb, ya)
        dot(ax, xt, ya)
        dot(ax, xt, yb)
    ax.text(1.85, 3.35, "120 Ω", ha="left", va="center", fontsize=8.5)
    ax.text(12.35, 3.35, "120 Ω", ha="right", va="center", fontsize=8.5)
    # bias at controller end
    rail(ax, 0.6, 5.8, "5 V")
    resistor_v(ax, 0.6, ya, 5.8, "560 Ω", side="left")
    wire(ax, [(0.6, ya), (1.6, ya)], c=BLUE)
    resistor_v(ax, 0.6, 0.5, yb, "560 Ω", side="left")
    wire(ax, [(0.6, yb), (1.6, yb)], c=GREEN)
    ground(ax, 0.6, 0.5)
    nodes = [(3.0, "ESP32 +\nMAX3485\n(client)"), (6.6, "Soil probe\n(server 1)"),
             (10.2, "Energy meter\n(server 2)")]
    for x, name in nodes:
        box(ax, x - 1.0, 4.8, 2.0, 1.6, name, fs=8.5)
        wire(ax, [(x - 0.3, 4.8), (x - 0.3, ya)], c=BLUE, lw=1.1)
        wire(ax, [(x + 0.3, 4.8), (x + 0.3, yb)], c=GREEN, lw=1.1)
        dot(ax, x - 0.3, ya, BLUE)
        dot(ax, x + 0.3, yb, GREEN)
        wire(ax, [(x + 0.8, 4.8), (x + 0.8, yg)], c=GRAY, lw=1.0)
        dot(ax, x + 0.8, yg, GRAY)
    ax.text(7.2, 0.3, "One daisy-chained twisted pair, terminators only at the two ends, "
            "bias at one place, short stubs", ha="center", fontsize=8.5)
    save(fig, "fig_rs485_bus.svg")


def can_arbitration():
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 4.6), gridspec_kw={"height_ratios": [1, 1.5]})
    bits = [1, 0, 1, 0, 0, 1, 1]
    x = np.arange(len(bits) + 1)
    canh = [3.5 if b == 0 else 2.5 for b in bits]
    canl = [1.5 if b == 0 else 2.5 for b in bits]
    a1.step(x, canh + [canh[-1]], where="post", color=RED, lw=1.8, label="CAN_H")
    a1.step(x, canl + [canl[-1]], where="post", color=BLUE, lw=1.8, label="CAN_L")
    for i, b in enumerate(bits):
        a1.text(i + 0.5, 3.85, "rec." if b else "dom.", ha="center", fontsize=8)
    a1.set_ylim(1.0, 4.2)
    a1.set_yticks([1.5, 2.5, 3.5])
    a1.set_ylabel("volts")
    a1.set_xticks([])
    a1.legend(loc="lower right", frameon=False, fontsize=8, ncol=2)
    a1.spines["bottom"].set_visible(False)

    ida = [(0x100 >> (10 - i)) & 1 for i in range(11)]
    idb = [(0x120 >> (10 - i)) & 1 for i in range(11)]
    n = 11
    bus = [a & b for a, b in zip(ida, idb)]
    lost = next(i for i in range(n) if ida[i] != idb[i])
    rows = [("node A 0x100", ida, n, GREEN, 4), ("node B 0x120", idb, lost + 1, RED, 2),
            ("bus", bus, n, INK, 0)]
    for name, seq, upto, c, off in rows:
        xs = np.arange(upto + 1)
        a2.step(xs, [off + v for v in seq[:upto]] + [off + seq[upto - 1]], where="post",
                color=c, lw=1.8)
        a2.text(-0.3, off + 0.5, name, ha="right", va="center", fontsize=8.5, color=c)
        for i in range(upto):
            a2.text(i + 0.5, off + 1.15, str(seq[i]), ha="center", fontsize=7.5, color=c)
    a2.axvspan(lost, lost + 1, color=GRAY, alpha=0.25)
    a2.text(lost + 1.1, 2.4, "B sends 1, sees 0:\nB stops, A continues", fontsize=8.5)
    a2.set_xlim(-3.2, n + 0.2)
    a2.set_ylim(-0.4, 5.6)
    a2.set_yticks([])
    a2.set_xticks(np.arange(n) + 0.5)
    a2.set_xticklabels([f"{10 - i}" for i in range(n)], fontsize=7.5)
    a2.set_xlabel("identifier bit (sent most significant first)")
    a2.spines["left"].set_visible(False)
    fig.tight_layout()
    save(fig, "fig_can_arbitration.svg")


def greenhouse_arch():
    fig, ax = canvas(6.8, 4.5, (0, 14.6), (0, 9.6))
    ax.add_patch(FancyBboxPatch((0.1, 0.2), 8.4, 9.0, boxstyle="round,pad=0.02,rounding_size=0.2",
                                fc="#f0fdf4", ec=GREEN, lw=1.2, ls="--"))
    ax.text(0.4, 8.75, "Greenhouse and workshop", fontsize=9, fontweight="bold", color=GREEN)
    ax.add_patch(FancyBboxPatch((9.1, 0.2), 5.4, 9.0, boxstyle="round,pad=0.02,rounding_size=0.2",
                                fc="#eff6ff", ec=BLUE, lw=1.2, ls="--"))
    ax.text(9.4, 8.75, "Raspberry Pi 5 gateway", fontsize=9, fontweight="bold", color=BLUE)
    # greenhouse side
    box(ax, 4.6, 7.0, 3.5, 1.3, "Climate node\nESP32 + BME280\n(Wi-Fi, deep sleep)", fs=8)
    box(ax, 4.6, 3.9, 3.5, 2.2, "Bench node\nESP32\nWi-Fi + RS-485\n+ CAN", fs=8)
    box(ax, 0.4, 5.3, 3.0, 1.2, "Soil probe\n(Modbus RTU)", fs=8, fc="#fff7ed", ec=ORANGE)
    box(ax, 0.4, 3.1, 3.0, 1.5, "Pump controller\nESP32 + MOSFET\n(CAN only)", fs=8,
        fc="#fef2f2", ec=RED)
    box(ax, 0.4, 0.5, 3.0, 1.9, "Zigbee sensors\ndoor, cold frames,\nESP32-H2 node", fs=8)
    box(ax, 4.6, 0.7, 3.5, 1.5, "Zigbee routers\n(smart plugs)", fs=8)
    # gateway side
    box(ax, 9.5, 6.9, 4.1, 1.3, "Mosquitto\nMQTT broker", fs=8.5, fc="#dbeafe", bold=True)
    box(ax, 9.5, 5.0, 4.1, 1.3, "Home Assistant or\nNode-RED dashboard", fs=8)
    box(ax, 9.5, 3.4, 4.1, 1.0, "alerts.py (systemd)", fs=8)
    box(ax, 9.5, 0.7, 4.1, 1.5, "Zigbee2MQTT +\nUSB coordinator", fs=8)

    def link(pts, c, lw=1.5):
        wire(ax, pts, c=c, lw=lw)

    def label(x, y, t, c):
        ax.text(x, y, t, fontsize=7.5, color=c, ha="center", va="bottom")

    link([(8.1, 7.65), (9.5, 7.65)], BLUE)
    label(8.8, 7.75, "Wi-Fi", BLUE)
    link([(8.1, 5.4), (8.8, 5.4), (8.8, 7.25), (9.5, 7.25)], BLUE)
    label(8.45, 5.5, "Wi-Fi", BLUE)
    link([(3.4, 5.9), (4.6, 5.9)], ORANGE)
    label(4.0, 6.0, "RS-485", ORANGE)
    link([(3.4, 4.2), (4.6, 4.2)], RED)
    label(4.0, 4.3, "CAN", RED)
    link([(3.4, 1.45), (4.6, 1.45)], GREEN)
    label(4.0, 1.55, "mesh", GREEN)
    link([(8.1, 1.45), (9.5, 1.45)], GREEN)
    label(8.8, 1.55, "802.15.4", GREEN)
    # MQTT spine on the right of the gateway
    link([(13.6, 7.55), (14.1, 7.55), (14.1, 1.45), (13.6, 1.45)], BLUE)
    for y in (5.65, 3.9):
        link([(14.1, y), (13.6, y)], BLUE)
    ax.text(14.3, 4.6, "MQTT", fontsize=7.5, color=BLUE, rotation=90, va="center")
    save(fig, "fig_greenhouse_arch.svg")

def mosfet_switch():
    fig, ax = canvas(6.6, 3.6, (0, 13), (0, 7.2))
    rail(ax, 6.0, 6.6, "+12 V")
    wire(ax, [(6.0, 6.6), (6.0, 6.2)])
    box(ax, 5.0, 4.6, 2.0, 1.6, "Load\n(pump\nor fan)", fs=8.5, fc="#fff7ed", ec=ORANGE)
    # flyback diode across the load (cathode at +12 V)
    wire(ax, [(6.0, 6.4), (8.2, 6.4), (8.2, 5.75)])
    dot(ax, 6.0, 6.4)
    ax.plot([7.95, 8.45], [5.75, 5.75], color=INK, lw=1.8)
    ax.fill([7.95, 8.45, 8.2], [5.05, 5.05, 5.7], color=INK)
    wire(ax, [(8.2, 5.05), (8.2, 4.3), (6.0, 4.3)])
    ax.text(8.6, 5.4, "flyback diode\n(1N5819, cathode to +)", fontsize=8, va="center")
    wire(ax, [(6.0, 4.6), (6.0, 3.6)])
    dot(ax, 6.0, 4.3)
    # MOSFET symbol (simplified N-channel)
    wire(ax, [(6.0, 3.6), (5.6, 3.6), (5.6, 2.2), (6.0, 2.2)])
    wire(ax, [(5.35, 3.7), (5.35, 2.1)], lw=2.2)
    ax.annotate("", xy=(5.65, 2.9), xytext=(6.0, 2.9), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))
    wire(ax, [(6.0, 2.9), (6.0, 2.2)])
    ax.text(6.2, 3.6, "D", fontsize=9, va="center")
    ax.text(6.2, 2.2, "S", fontsize=9, va="center")
    ax.text(6.3, 2.9, "logic-level\nN-MOSFET", fontsize=8, va="center")
    wire(ax, [(6.0, 2.2), (6.0, 1.2)])
    ground(ax, 6.0, 1.2)
    ax.text(6.4, 0.95, "ground, shared with the MCU", fontsize=8, va="center")
    # gate drive
    wire(ax, [(5.35, 2.9), (4.4, 2.9)])
    ax.text(5.15, 3.1, "G", fontsize=9, ha="center")
    resistor_h(ax, 2.2, 4.4, 2.9, "100 Ω")
    wire(ax, [(1.6, 2.9), (2.2, 2.9)])
    box(ax, 0.2, 2.3, 1.4, 1.2, "MCU\nGPIO", fs=8.5)
    dot(ax, 4.4, 2.9)
    resistor_v(ax, 4.4, 1.2, 2.9, "100 kΩ\npull-down", side="left")
    wire(ax, [(4.4, 1.2), (6.0, 1.2)])
    dot(ax, 6.0, 1.2)
    save(fig, "fig_mosfet_switch.svg")


def can_frame():
    # (label, real bits, drawn width): widths are not to scale so every field stays legible
    fields = [("SOF", 1, 3.2), ("Identifier", 11, 9), ("RTR,\nIDE, r0", 3, 5), ("DLC", 4, 4),
              ("Data\n(0–8 bytes)", 64, 14), ("CRC", 15, 7), ("CRC\ndelim", 1, 4.2),
              ("ACK", 2, 3.6), ("EOF", 7, 4), ("IFS", 3, 3.4)]
    colors = [GRAY, BLUE, GRAY, GREEN, "#fde68a", RED, GRAY, ORANGE, GRAY, "#e2e8f0"]
    width = sum(d for *_, d in fields)
    fig, ax = plt.subplots(figsize=(6.6, 1.9))
    x = 0
    for (name, bits, d), c in zip(fields, colors):
        ax.add_patch(Rectangle((x, 0), d, 1, fc=c, ec=INK, lw=0.8, alpha=0.55))
        ax.text(x + d / 2, 0.5, name, ha="center", va="center", fontsize=7.5)
        ax.text(x + d / 2, -0.1, f"{bits}", ha="center", va="top", fontsize=8, color=INK)
        x += d
    ax.text(-0.3, -0.1, "bits:", ha="right", va="top", fontsize=8)
    ax.text(width / 2, -0.6, "108 bits + 3 interframe = 111 with 8 data bytes, before bit stuffing "
            "(widths not to scale)", ha="center", va="top", fontsize=8)
    ax.annotate("arbitration field: lowest ID wins", xy=(7.7, 1.02), xytext=(14, 1.45),
                fontsize=8, color=BLUE, arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.8))
    ax.set_xlim(-3, width + 0.5)
    ax.set_ylim(-1.05, 1.8)
    ax.axis("off")
    save(fig, "fig_can_frame.svg")

if __name__ == "__main__":
    board_blocks()
    divider_levelshift()
    debounce()
    pwm()
    uart_frame()
    i2c_pullups()
    sleep_current()
    rs485_bus()
    can_arbitration()
    greenhouse_arch()
    mosfet_switch()
    can_frame()
