#!/usr/bin/env python3
"""Modbus RTU frames by hand: CRC-16, a read-holding-registers request, and a parser.

Run it with no arguments to see worked examples (no hardware needed):
    python3 modbus_rtu.py
Poll a real device through a USB-RS485 adapter (needs pyserial):
    uv run --with pyserial python modbus_rtu.py /dev/ttyUSB0 9600 1
Pro Enough Guide to Embedded Electronics, Sections 20 and 27.
"""
import struct
import sys


def crc16_modbus(data: bytes) -> int:
    """CRC-16/MODBUS: reflected polynomial 0xA001, initial value 0xFFFF."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def with_crc(pdu: bytes) -> bytes:
    """Append the CRC, low byte first (the one little-endian thing in Modbus)."""
    return pdu + struct.pack("<H", crc16_modbus(pdu))


def read_holding_request(slave: int, start: int, count: int) -> bytes:
    return with_crc(struct.pack(">BBHH", slave, 0x03, start, count))


def parse_read_holding_response(frame: bytes, slave: int, count: int) -> list[int]:
    if len(frame) < 5:
        raise ValueError("frame too short (timeout?)")
    if crc16_modbus(frame[:-2]) != struct.unpack("<H", frame[-2:])[0]:
        raise ValueError("CRC mismatch (noise, termination, baud rate?)")
    if frame[0] != slave:
        raise ValueError(f"reply from slave {frame[0]}, expected {slave}")
    if frame[1] & 0x80:
        raise ValueError(f"exception code {frame[2]} for function {frame[1] & 0x7F:#04x}")
    if frame[1] != 0x03 or frame[2] != 2 * count:
        raise ValueError("unexpected function code or byte count")
    return list(struct.unpack(f">{count}H", frame[3:3 + 2 * count]))


def char_time_s(baud: int, bits_per_char: int = 11) -> float:
    """One RTU character is 11 bits: start + 8 data + parity (or 2nd stop) + stop."""
    return bits_per_char / baud


def demo() -> None:
    req = read_holding_request(slave=1, start=0x0000, count=3)
    print("request :", req.hex(" "))
    # A plausible reply: moisture 31.4 %, temp 22.5 C, EC 412 uS/cm
    reply = with_crc(bytes([0x01, 0x03, 0x06]) + struct.pack(">HhH", 314, 225, 412))
    print("reply   :", reply.hex(" "))
    regs = parse_read_holding_response(reply, slave=1, count=3)
    print("decoded : moisture %.1f %%, temp %.1f C, EC %d uS/cm"
          % (regs[0] / 10, struct.unpack(">h", struct.pack(">H", regs[1]))[0] / 10, regs[2]))
    for baud in (9600, 19200):
        print(f"{baud:>5} baud: char {char_time_s(baud)*1e3:.3f} ms, "
              f"3.5-char gap {3.5*char_time_s(baud)*1e3:.2f} ms")
    bad = bytearray(reply)
    bad[4] ^= 0x01                         # flip one bit "on the wire"
    try:
        parse_read_holding_response(bytes(bad), 1, 3)
    except ValueError as e:
        print("1 flipped bit ->", e)


def poll(port: str, baud: int, slave: int) -> None:
    import serial  # pyserial
    with serial.Serial(port, baud, bytesize=8, parity="N", stopbits=1, timeout=0.3) as s:
        s.reset_input_buffer()
        s.write(read_holding_request(slave, 0, 3))
        reply = s.read(5 + 2 * 3)
        print(parse_read_holding_response(reply, slave, 3))


if __name__ == "__main__":
    if len(sys.argv) == 4:
        poll(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    else:
        demo()
