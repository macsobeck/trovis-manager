"""Encoding and batching of single-word TROVIS configuration and telemetry points."""

import math
from datetime import date
from decimal import Decimal


def numeric(value):
    return type(value) in (float, int) and math.isfinite(value)


def valid_month_day(raw):
    day, month = divmod(raw, 100)
    try:
        date(2000, month, day)
    except ValueError:
        return False
    return True


def decode(point, raw):
    if raw in point.get("invalidRaw", []):
        return None
    if point.get("signed") and raw >= 32768:
        raw -= 65536
    return float(Decimal(raw) * Decimal(str(point["scale"])))


def encode(point, value):
    if not numeric(value) or not point["min"] <= value <= point["max"]:
        raise ValueError("VALUE_OUT_OF_RANGE")
    val = Decimal(str(value))
    if (val - Decimal(str(point["min"]))) % Decimal(
        str(point.get("step", point["scale"]))
    ):
        raise ValueError("INVALID_STEP")
    raw = val / Decimal(str(point["scale"]))
    if raw != raw.to_integral_value():
        raise ValueError("INVALID_PRECISION")
    raw = int(raw)
    if point.get("format") == "date-ddmm" and not valid_month_day(raw):
        raise ValueError("INVALID_DATE")
    if point.get("format") == "time-hhmm" and raw % 100 not in (0, 15, 30, 45):
        raise ValueError("INVALID_TIME")
    if "choices" in point and raw not in (option[0] for option in point["choices"]):
        raise ValueError("VALUE_OUT_OF_RANGE")
    if point["kind"] == "coil" and raw not in (0, 1):
        raise ValueError("INVALID_COIL")
    lo, hi = (-32768, 32767) if point.get("signed") else (0, 65535)
    if not lo <= raw <= hi:
        raise ValueError("INVALID_ENCODING")
    return raw & 65535


def batches(points):
    """Only combine contiguous, documented addresses of the same kind."""
    blocks = []
    for p in sorted(points, key=lambda x: (x["kind"], x["address"])):
        if (
            blocks
            and blocks[-1][-1]["kind"] == p["kind"]
            and blocks[-1][-1]["address"] + 1 == p["address"]
            and len(blocks[-1]) < 32
        ):
            blocks[-1].append(p)
        else:
            blocks.append([p])
    return blocks
