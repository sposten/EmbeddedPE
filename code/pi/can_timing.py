#!/usr/bin/env python3
"""CAN bit timing: find prescaler / time-quanta splits for a target bit rate.

    python3 can_timing.py 8000000 250000      # MCP2515 with an 8 MHz crystal
    python3 can_timing.py 80000000 500000     # ESP32 TWAI (80 MHz APB clock)
Pro Enough Guide to Embedded Electronics, Section 22.
"""
import sys


def solutions(f_clk: int, bitrate: int, target_sp: float = 0.875, even_only: bool = True):
    """Yield (prescaler, total_tq, tseg1, tseg2, sample_point) for exact rates.

    One bit = 1 sync tq + TSEG1 (prop + phase1) + TSEG2 (phase2) time quanta.
    Both MCP2515 (TQ = 2*(BRP+1)/FOSC) and classic ESP32 TWAI require even prescalers (2..128).
    """
    step = 2 if even_only else 1
    for brp in range(step, 129, step):
        tq_per_bit, rem = divmod(f_clk, brp * bitrate)
        if rem or not 8 <= tq_per_bit <= 25:
            continue
        tseg2 = max(2, round(tq_per_bit * (1 - target_sp)))
        tseg1 = tq_per_bit - 1 - tseg2
        if not 2 <= tseg1 <= 16 or tseg2 > 8:
            continue
        yield brp, tq_per_bit, tseg1, tseg2, (1 + tseg1) / tq_per_bit


def main() -> None:
    f_clk = int(sys.argv[1]) if len(sys.argv) > 1 else 8_000_000
    rate = int(sys.argv[2]) if len(sys.argv) > 2 else 250_000
    print(f"clock {f_clk/1e6:g} MHz, target {rate/1e3:g} kbit/s, bit time {1e6/rate:g} us")
    found = False
    for brp, n, t1, t2, sp in solutions(f_clk, rate):
        found = True
        print(f"  prescaler {brp:>3}: {n:>2} tq/bit (1 + {t1} + {t2}), sample point {sp:.1%}")
    if not found:
        print("  no exact solution: change the crystal or the bit rate")


if __name__ == "__main__":
    main()
