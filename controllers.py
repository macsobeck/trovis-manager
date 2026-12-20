"""Supported controller variants and their version-specific catalogs."""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
DEFAULT_CONTROLLER = "5573-1-311"
# Manufacturer register numbers converted to zero-based Modbus addresses.
STATION_ADDRESS = 142  # HR40143 (read-only)
CONTROLLER_ID = 5      # HR40006
SPECIAL_FUNCTIONS = 4  # HR40005
RESTART_ARM = 0x1732   # SAMSON Bootmanager 1.62, special-functions enable
RESTART_COMMAND = 2    # "Regler neu gestartet" branch, separate from firmware transfer

MODE_CHOICES = [[1, "Auto", "Auto"], [2, "Standby", "Standby"],
                [4, "Day", "Day"], [5, "Night", "Night"]]
MODE_TARGETS = ((105, 88, 73), (111, 94, 76))

CONTROLLERS = {
    DEFAULT_CONTROLLER: {
        "model": "5573-1",
        "firmware": "3.11",
        # Documented support range displayed in the UI. Identity acceptance uses profile.json.
        "firmwareSeries": "3.08–3.11",
        "firmwareRaw": 311,
        "nativeFirmwares": (308, 309, 310, 311),
        "system": "2.1",
        "systemRaw": 21,
        "database": "5573_1",
        "profile": "profile.json",
        "catalog": "config_catalog.json",
    },
    "5573-214": {
        "model": "5573",
        "firmware": "2.14",
        "firmwareSeries": "2.10–2.19",
        "firmwareRaw": 214,
        "nativeFirmwares": (214,),
        "system": "2.1",
        "systemRaw": 21,
        "database": "5573",
        "profile": "profile_214.json",
        "catalog": "config_catalog_214.json",
    },
}


def load_controller(key):
    profile = CONTROLLERS[key]
    return profile, json.loads((BASE / profile["profile"]).read_text(encoding="utf-8"))


def operating_modes(firmware):
    # The 2.14 table exposes the external setpoint register and ownership coil.
    # From the 2.54 table, use the effective mode that includes external inputs.
    circuits = (
        ("rk1", "Betriebsmodus Heizung", "Heating operating mode"),
        ("dhw", "Betriebsmodus Trinkwasser", "Hot water operating mode"),
    )
    for (group, de, en), (command, ownership, effective) in zip(circuits, MODE_TARGETS):
        yield dict(
            id=f"{group}.operating-mode", de=de, en=en, group=group, kind="holding",
            address=command if firmware == 214 else effective, command=command,
            ownership=ownership, reference=f"HR{40001 + command} / CL{ownership + 1}",
            scale=1, signed=False, unit="", write=True, min=1, max=5, step=1,
            demoRaw=1, choices=MODE_CHOICES, format="operating-mode",
        )


def matches_identity(document, identity):
    if not isinstance(identity, dict):
        return False
    for key, definition in document["identity"].items():
        value = identity.get(key)
        if type(value) is not int:
            return False
        if "rawRange" in definition:
            minimum, maximum = definition["rawRange"]
            if not minimum <= value <= maximum:
                return False
        else:
            expected = definition["raw"]
            allowed = expected if isinstance(expected, list) else [expected]
            if value not in allowed:
                return False
    return True
