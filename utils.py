# -*- coding: utf-8 -*-
"""
Small, dependency-free helper functions used across the CANable tool:
- kbit/s <-> bit/s conversion
- CAN ID / hex byte string parsing (with friendly error messages)
- CAN / CAN-FD valid payload length lookup (for DLC validation)

Keeping these pure functions (no Qt, no python-can) makes them trivial to
unit test on their own.
"""

from __future__ import annotations

# Valid CAN-FD payload lengths. CAN-FD DLC codes 0-8 map 1:1 to a length of
# 0-8 bytes; DLC codes 9-15 map to the longer, non-linear lengths below.
FD_LENGTHS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64]

# Classic CAN only ever carries 0-8 data bytes.
CLASSIC_LENGTHS = list(range(0, 9))


class ParseError(ValueError):
    """Raised for any user-input parsing problem; message is UI-ready."""


def kbits_to_bps(text: str) -> int:
    """Convert a kbit/s field (as typed by the user) into bit/s for python-can.

    Accepts plain integers or decimals, e.g. "500" -> 500000, "83.333" -> 83333.
    """
    text = (text or "").strip()
    if not text:
        raise ParseError("Bitrate field is empty.")
    try:
        value = float(text)
    except ValueError as exc:
        raise ParseError(f"'{text}' is not a valid number.") from exc
    if value <= 0:
        raise ParseError("Bitrate must be greater than 0.")
    return int(round(value * 1000))


def parse_percent(text: str, field_name: str = "value") -> float:
    """Parse a sample-point style percentage field (e.g. "80" -> 80.0)."""
    text = (text or "").strip()
    if not text:
        raise ParseError(f"{field_name} field is empty.")
    try:
        value = float(text)
    except ValueError as exc:
        raise ParseError(f"'{text}' is not a valid number for {field_name}.") from exc
    if not (50.0 <= value <= 100.0):
        raise ParseError(f"{field_name} should be between 50 and 100 (%).")
    return value


def parse_can_id(text: str) -> int:
    """Parse a CAN ID typed in hex (with or without a '0x' prefix).

    CAN IDs are conventionally shown/entered in hex (as in your example
    script's 0x2205C0 style constants), so this always treats the text as
    hexadecimal.
    """
    text = (text or "").strip()
    if not text:
        raise ParseError("Message ID cannot be empty.")
    cleaned = text[2:] if text.lower().startswith("0x") else text
    try:
        value = int(cleaned, 16)
    except ValueError as exc:
        raise ParseError(f"'{text}' is not a valid hex CAN ID.") from exc
    if value < 0 or value > 0x1FFFFFFF:
        raise ParseError("CAN ID out of range (max 0x1FFFFFFF for extended IDs).")
    return value


def parse_data_bytes(text: str) -> bytes:
    """Parse a space/comma separated hex byte string, e.g. '11 22 AA' -> bytes."""
    text = (text or "").strip()
    if not text:
        return b""
    parts = text.replace(",", " ").split()
    values = []
    for part in parts:
        try:
            v = int(part, 16)
        except ValueError as exc:
            raise ParseError(f"'{part}' is not a valid hex byte.") from exc
        if not (0 <= v <= 0xFF):
            raise ParseError(f"Byte value out of range: '{part}' (must be 00-FF).")
        values.append(v)
    return bytes(values)


def nearest_valid_length(n: int, fd: bool) -> int:
    """Round a data length up to the nearest valid CAN/CAN-FD frame length."""
    table = FD_LENGTHS if fd else CLASSIC_LENGTHS
    for length in table:
        if length >= n:
            return length
    return table[-1]


def is_valid_length(n: int, fd: bool) -> bool:
    table = FD_LENGTHS if fd else CLASSIC_LENGTHS
    return n in table


def format_can_id(can_id: int, extended: bool) -> str:
    width = 8 if extended else 3
    return f"0x{can_id:0{width}X}"


def format_data(data: bytes) -> str:
    return " ".join(f"{b:02X}" for b in data)
