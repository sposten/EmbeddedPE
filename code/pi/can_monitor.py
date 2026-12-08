#!/usr/bin/env python3
"""Watch (and optionally drive) the greenhouse CAN link from the Pi with python-can.

    uv run --with python-can python can_monitor.py                 # listen on can0
    uv run --with python-can python can_monitor.py --pump on       # send one command
    uv run --with python-can python can_monitor.py --selftest      # no hardware: virtual bus
Pro Enough Guide to Embedded Electronics, Sections 23 and 29.
"""
import argparse
import struct
import time

import can

CMD_ID, STATUS_ID = 0x100, 0x120


def decode(msg: can.Message) -> str:
    if msg.arbitration_id == STATUS_ID and msg.dlc >= 4:
        on, flow, faults = msg.data[0], struct.unpack(">H", msg.data[1:3])[0], msg.data[3]
        return f"pump status: {'ON' if on else 'OFF'}, flow {flow} mL/min, faults {faults:#04x}"
    if msg.arbitration_id == CMD_ID and msg.dlc >= 1:
        return f"pump command: {'ON' if msg.data[0] else 'OFF'}"
    return f"id {msg.arbitration_id:#05x} data {msg.data.hex(' ')}"


def selftest() -> None:
    with can.Bus(interface="virtual", channel="test") as pump, \
         can.Bus(interface="virtual", channel="test") as pi:
        pi.send(can.Message(arbitration_id=CMD_ID, data=[1], is_extended_id=False))
        cmd = pump.recv(1.0)
        print("pump saw ->", decode(cmd))
        pump.send(can.Message(arbitration_id=STATUS_ID, data=[1, 0x03, 0x52, 0],
                              is_extended_id=False))
        print("pi saw   ->", decode(pi.recv(1.0)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--channel", default="can0")
    ap.add_argument("--pump", choices=["on", "off"])
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    with can.Bus(interface="socketcan", channel=args.channel) as bus:
        if args.pump:
            bus.send(can.Message(arbitration_id=CMD_ID, data=[args.pump == "on"],
                                 is_extended_id=False))
        for msg in bus:                               # iterate forever
            print(f"{time.strftime('%H:%M:%S')} {decode(msg)}", flush=True)


if __name__ == "__main__":
    main()
