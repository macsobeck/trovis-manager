"""Compare recorded readable address spans with current Manager profiles."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from controllers import CONTROLLERS, CONTROLLER_ID, SPECIAL_FUNCTIONS, STATION_ADDRESS, operating_modes
from schedule_rules import points as schedule_points

SCAN_FILES = (
    Path(__file__).with_name("controller-scans-2026-12-23.txt"),
    Path(__file__).with_name("controller-scans-discussion-99.txt"),
)


def read_scans(path):
    for section in re.split(r"(?=^# TROVIS )", path.read_text(encoding="utf-8"), flags=re.M):
        if not section.strip():
            continue
        title = section.splitlines()[0].removeprefix("# ")
        ranges = {}
        for line in section.splitlines():
            match = re.fullmatch(
                r"(REGISTER_RANGES|COIL_RANGES|UNKNOWN_REGISTERS|UNKNOWN_COILS)\s*=\s*"
                r"_(?:hr|cl)_ranges\((.*)\)\s*", line
            )
            if match:
                key, raw = match.groups()
                pairs = re.findall(r"\((\d+),\s*(\d+)\)", raw)
                ranges[key] = {
                    address
                    for start, end in pairs
                    for address in range(int(start), int(end) + 1)
                }
        readable = {("HR", n) for n in ranges["REGISTER_RANGES"]}
        readable.update(("CL", n) for n in ranges["COIL_RANGES"])
        unknown = {("HR", n) for n in ranges.get("UNKNOWN_REGISTERS", ())}
        unknown.update(("CL", n) for n in ranges.get("UNKNOWN_COILS", ()))
        if readable & unknown:
            raise ValueError(f"Overlapping readable and unresolved ranges: {title}")
        yield title, readable, unknown


def scan_address(point):
    if point["kind"] == "holding":
        return "HR", point["address"] + 40001
    if point["kind"] == "coil":
        return "CL", point["address"] + 1
    raise ValueError(f"Unsupported register kind: {point['kind']}")


def profile_addresses(controller):
    profile = json.loads((ROOT / controller["profile"]).read_text(encoding="utf-8"))
    catalog = json.loads((ROOT / controller["catalog"]).read_text(encoding="utf-8"))
    modes = list(operating_modes(controller["firmwareRaw"]))
    addresses = {
        scan_address(point)
        for point in (
            *profile["points"], *catalog["points"], *catalog.get("diagnostics", ()),
            *schedule_points(), *modes,
        )
    }
    addresses.update(("HR", definition["address"] + 40001) for definition in profile["identity"].values())
    addresses.update(("HR", mode["command"] + 40001) for mode in modes)
    addresses.update(("CL", mode["ownership"] + 1) for mode in modes)
    addresses.update(("HR", address + 40001) for address in (CONTROLLER_ID, SPECIAL_FUNCTIONS, STATION_ADDRESS))
    return addresses


def format_addresses(addresses):
    return ", ".join(f"{kind}{address}" for kind, address in sorted(addresses)) or "—"


def main():
    profiles = {key: profile_addresses(controller) for key, controller in CONTROLLERS.items()}
    scans = (scan for path in SCAN_FILES for scan in read_scans(path))
    for title, readable, unknown in scans:
        hr = sum(kind == "HR" for kind, _ in readable)
        cl = sum(kind == "CL" for kind, _ in readable)
        print(f"{title} | HR {hr} | CL {cl}")
        for key, addresses in profiles.items():
            unresolved = addresses & unknown
            outside = addresses - readable - unknown
            print(f"  {key}: {len(addresses & readable)}/{len(addresses)} readable")
            if unresolved:
                print(f"    Unresolved: {format_addresses(unresolved)}")
            if outside:
                print(f"    Outside readable ranges: {format_addresses(outside)}")


if __name__ == "__main__":
    main()
