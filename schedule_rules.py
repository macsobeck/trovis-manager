"""Encoding of the standard TROVIS 5500 weekly program registers."""

import re

WEEKDAYS = (
    ("mon", "Montag", "Monday"),
    ("tue", "Dienstag", "Tuesday"),
    ("wed", "Mittwoch", "Wednesday"),
    ("thu", "Donnerstag", "Thursday"),
    ("fri", "Freitag", "Friday"),
    ("sat", "Samstag", "Saturday"),
    ("sun", "Sonntag", "Sunday"),
)

# SAMSON, Zugriff auf die Zeitprogramme der Fernheizungsregler der Serie 5500,
# 16.09.2020, pp. 1–2. The table uses one-based holding register numbers.
PROGRAMS = (
    ("hk1", "Heizkreis 1", "Heating circuit 1", 3000, 1801, True),
    ("hk2", "Heizkreis 2", "Heating circuit 2", 3042, 1901, True),
    ("dhw", "Warmwasser", "Hot water", 3126, 2101, True),
    ("zp", "Zirkulationspumpe", "Circulation pump", 3168, 2201, True),
    ("mbus", "Zählerbus", "Meter bus", 3210, None, False),
)


def points():
    result = []
    for program, de, en, register, native, writable in PROGRAMS:
        for day, (weekday, de_day, en_day) in enumerate(WEEKDAYS):
            key = f"week.{program}.{weekday}"
            for offset in range(6):
                span = f"{offset * 4:02}:00–{(offset + 1) * 4:02}:00"
                item = dict(
                    id=f"{key}.{offset}",
                    de=f"{de} · {de_day} · {span}",
                    en=f"{en} · {en_day} · {span}",
                    address=register - 1 + day * 6 + offset,
                    kind="holding",
                    scale=1,
                    signed=False,
                    unit="",
                    group="schedule",
                    write=writable,
                    min=0,
                    max=65535,
                    step=1,
                )
                if writable:
                    item.update(
                        writeGroup=key,
                        nativeSchedule=str(native + day),
                        nativeWord=offset,
                        deGroup=f"{de} · {de_day}",
                        enGroup=f"{en} · {en_day}",
                    )
                result.append(item)
    for index in range(20):
        result.append(
            dict(
                id=f"holiday.{index + 1}",
                de=f"Feiertag {index + 1}",
                en=f"Holiday {index + 1}",
                address=3499 + index,
                kind="holding",
                scale=1,
                signed=False,
                unit="",
                group="calendar",
                write=False,
            )
        )
    for index in range(10):
        for offset, (key, de, en) in enumerate(
            (
                ("start", "Beginn", "Start"),
                ("end", "Ende", "End"),
                ("circuit", "Regelkreis", "Circuit"),
            )
        ):
            result.append(
                dict(
                    id=f"vacation.{index + 1}.{key}",
                    de=f"Ferien {index + 1} · {de}",
                    en=f"Vacation {index + 1} · {en}",
                    address=3519 + index * 3 + offset,
                    kind="holding",
                    scale=1,
                    signed=False,
                    unit="",
                    group="calendar",
                    write=False,
                    demoRaw=15 if key == "circuit" else 0,
                )
            )
    return result


def intervals(words):
    """Turn six little-bit-order holding registers into daily minute ranges."""
    start = None
    for quarter in range(96):
        on = bool(words[quarter // 16] & (1 << (quarter % 16)))
        if on and start is None:
            start = quarter * 15
        if not on and start is not None:
            yield start, quarter * 15
            start = None
    if start is not None:
        yield start, 1440


def validate_schedule(group, words):
    return (
        group.startswith("week.")
        and len(words) == 6
        and all(type(word) is int and 0 <= word <= 65535 for word in words)
        and len(list(intervals(words))) <= 3
    )


def decode_native_day(text):
    """Return the raw words stored in a native TROVIS-VIEW day entry."""
    if not isinstance(text, str) or not re.fullmatch(r"[a-fA-F0-9]{24}", text):
        return None
    day = bytes.fromhex(text)
    return [int.from_bytes(day[i : i + 2], "little") for i in range(0, 12, 2)]
