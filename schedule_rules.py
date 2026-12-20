"""Encoding of the standard TROVIS 5500 weekly program registers."""

import re
from itertools import permutations

from registers import valid_month_day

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
CALENDARS = {
    "calendar.holidays": (20, 1, "Feiertage", "Public holidays"),
    "calendar.vacations": (30, 3, "Ferien", "Vacation periods"),
}
PROGRAMS = (
    ("hk1", "Heizkreis Rk1", "Heating circuit Rk1", 3000, 1801, True),
    ("hk2", "Heizkreis Rk2", "Heating circuit Rk2", 3042, 1901, True),
    ("dhw", "Trinkwasserkreis", "Domestic hot water circuit", 3126, 2101, True),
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
                    group=f"schedule.{program}",
                    scheduleKey=key,
                    deDay=de_day,
                    enDay=en_day,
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
    for key, (size, stride, title_de, title_en) in CALENDARS.items():
        holiday = stride == 1
        register = 3500 if holiday else 3520
        parts = (("", "", ""),) if holiday else (
            (".start", " · Beginn", " · Start"),
            (".end", " · Ende", " · End"),
            (".circuit", " · Regelkreis", " · Circuit"),
        )
        for index in range(size // stride):
            for offset, (suffix, de, en) in enumerate(parts):
                hr = register + index * stride + offset
                stem = "holiday" if holiday else "vacation"
                name_de, name_en = ("Feiertag", "Holiday") if holiday else ("Ferien", "Vacation")
                result.append(
                    dict(
                        id=f"{stem}.{index + 1}{suffix}",
                        de=f"{name_de} {index + 1}{de}",
                        en=f"{name_en} {index + 1}{en}",
                        address=hr - 1,
                        kind="holding",
                        scale=1,
                        signed=False,
                        unit="",
                        group=stem,
                        reference=f"HR{hr}",
                        format="circuit-mask" if suffix == ".circuit" else "calendar-word",
                        calendarKey=key,
                        writeGroup=key,
                        deGroup=title_de,
                        enGroup=title_en,
                        write=True,
                        min=0,
                        max=65535,
                        step=1,
                        demoRaw=0,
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


def valid_words(words, length=6):
    return (
        isinstance(words, list)
        and len(words) == length
        and all(type(word) is int and 0 <= word <= 65535 for word in words)
    )


def validate_schedule(group, words):
    return (
        group.startswith("week.")
        and valid_words(words)
        and len(list(intervals(words))) <= 3
    )


def schedule_write_order(group, current, desired):
    """Find a single-register sequence that keeps the whole day valid."""
    changed = [index for index, value in enumerate(desired) if value != current[index]]
    for order in permutations(changed):
        intermediate = current.copy()
        for index in order:
            intermediate[index] = desired[index]
            if not validate_schedule(group, intermediate):
                break
        else:
            return order
    return None


def calendar_rows(key, words):
    _, stride, _, _ = CALENDARS[key]
    for start in range(0, len(words), stride):
        row = words[start : start + stride]
        if 0 in row:
            break
        if stride != 1 or row[0] != 9999:
            yield row


def calendar_matches(key, actual, expected):
    return list(calendar_rows(key, actual)) == list(calendar_rows(key, expected))


def calendar_entry_keys(key, words):
    occurrences = {}
    for row in calendar_rows(key, words):
        dates = "/".join(str(word) for word in row)
        occurrence = occurrences.get(dates, 0) + 1
        occurrences[dates] = occurrence
        yield f"{dates}/{occurrence}"


def validate_group(key, words):
    if key not in CALENDARS:
        return validate_schedule(key, words)
    length, stride, _, _ = CALENDARS[key]
    if not valid_words(words, length):
        return False

    # Zero terminates the list. Keep the remaining slots empty when writing.
    # A legacy 9999 holiday is skipped by the controller without ending its list.
    ended = False
    for i in range(0, length, stride):
        row = words[i : i + stride]
        if not any(row) or (stride == 3 and row[:2] == [0, 0] and 0 <= row[2] <= 15):
            # Some existing files retain the circuit mask after both dates are cleared.
            ended = True
        elif ended:
            return False
        elif stride == 1:
            if row[0] != 9999 and not valid_month_day(row[0]):
                return False
        elif not (valid_month_day(row[0]) and valid_month_day(row[1]) and 1 <= row[2] <= 15):
            return False
    return True


def decode_native_day(text):
    """Return the raw words stored in a native TROVIS-VIEW day entry."""
    if not isinstance(text, str) or not re.fullmatch(r"[a-fA-F0-9]{24}", text):
        return None
    day = bytes.fromhex(text)
    return [int.from_bytes(day[i : i + 2], "little") for i in range(0, 12, 2)]
