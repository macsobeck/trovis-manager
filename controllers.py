"""Supported controller variants and their version-specific catalogs."""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
DEFAULT_CONTROLLER = "5573-1-311"
CONTROLLERS = {
    DEFAULT_CONTROLLER: {
        "model": "5573-1",
        "firmware": "3.11",
        "firmwareRaw": 311,
        "system": "2.1",
        "systemRaw": 21,
        "database": "5573_1",
        "profile": "profile.json",
        "catalog": "config_catalog.json",
    },
    "5573-214": {
        "model": "5573",
        "firmware": "2.14",
        "firmwareRaw": 214,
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


def matches_identity(document, identity):
    if not isinstance(identity, dict):
        return False
    for key, definition in document["identity"].items():
        expected = definition["raw"]
        allowed = expected if isinstance(expected, list) else [expected]
        value = identity.get(key)
        if type(value) is not int or value not in allowed:
            return False
    return True
