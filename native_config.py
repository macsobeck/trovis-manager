"""Local archive for original TROVIS-VIEW files. This module has no device I/O."""

import hashlib
import io
import json
import re
import sqlite3
import time
import zipfile
import zlib
from decimal import Decimal, InvalidOperation
from urllib.parse import parse_qs, quote
from xml.etree import ElementTree

from controllers import CONTROLLERS
from schedule_rules import decode_native_day


MAX_UPLOAD = 1024 * 1024
MAX_XML = 4 * 1024 * 1024
MAX_PARAMETERS = 10000
PREFIX = "/api/native-config"


def image_info(value):
    """Recognize a bounded native configuration image without interpreting its bytes."""
    if not value or len(value) > 20000:
        return None
    try:
        binary = bytes.fromhex(value)
        if binary[18:21] != b"\x1f\x8b\x08":
            return None
        member = zlib.decompressobj(16 + zlib.MAX_WBITS)
        image = member.decompress(binary[18:], 4097)
        if (
            len(image) == 4096
            and member.eof
            and not member.unused_data
            and not member.unconsumed_tail
        ):
            return {"bytes": len(image), "sha256": hashlib.sha256(image).hexdigest()}
    except (ValueError, zlib.error):
        pass
    return None


def parse_original(blob):
    """Return file-derived metadata and rows. Keep original bytes for every download."""
    if not 0 < len(blob) <= MAX_UPLOAD:
        raise ValueError("NATIVE_FILE_SIZE")
    try:
        with zipfile.ZipFile(io.BytesIO(blob)) as archive:
            files = archive.infolist()
            if len(files) != 1 or files[0].filename != "compressedData":
                raise ValueError("NATIVE_FILE_FORMAT")
            info = files[0]
            if not 0 < info.file_size <= MAX_XML or info.flag_bits & 1:
                raise ValueError("NATIVE_FILE_FORMAT")
            if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError("NATIVE_FILE_FORMAT")
            # ZipExtFile bounds output by the advertised size and verifies CRC on EOF.
            with archive.open(info) as member:
                xml = member.read(MAX_XML + 1)
            if len(xml) != info.file_size:
                raise ValueError("NATIVE_FILE_FORMAT")
        text = xml.decode("utf-8-sig")
        if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper() or "\0" in text:
            raise ValueError("NATIVE_FILE_FORMAT")
        root = ElementTree.fromstring(text)
    except (
        zipfile.BadZipFile,
        UnicodeError,
        ElementTree.ParseError,
        zlib.error,
        EOFError,
    ) as exc:
        raise ValueError("NATIVE_FILE_FORMAT") from exc
    database = root.findtext("Header/Database")
    if root.tag != "Trovis_View_File" or database not in ("5573", "5573_1"):
        raise ValueError("NATIVE_DEVICE_TYPE")
    version = root.findtext("Header/Version", "")
    parameters = root.findall("Parameter")
    if (
        not version.isascii()
        or not version.isdigit()
        or not 1 <= len(parameters) <= MAX_PARAMETERS
    ):
        raise ValueError("NATIVE_FILE_FORMAT")
    rows = []
    for row in parameters:
        item = row.findtext("Item", "")
        if not re.fullmatch(r"[0-9]{1,10}", item):
            raise ValueError("NATIVE_FILE_FORMAT")
        rows.append(
            {
                "item": item,
                "value": row.findtext("Value"),
                "state": row.findtext("StateEx"),
            }
        )
    by_id = {r["item"]: r for r in rows}
    # TROVIS-VIEW 2.14 stores the module branch (210), and reports the
    # installed firmware separately in item 2 and the plant in item 6.
    old_module = database == "5573"
    firmware = by_id.get("2", {}).get("value") if old_module else version
    system = by_id.get("6" if old_module else "5", {}).get("value")
    consistent = root.findtext("Data/ConsistentDataset", "").casefold()
    meta = {
        "database": database,
        "moduleVersion": version,
        "firmware": firmware,
        "systemRaw": system,
        "fileVersion": root.findtext("Header/FileVersion"),
        "tool": root.findtext("Header/ToolID"),
        "created": root.findtext("Data/CreationTime"),
        "modified": root.findtext("Data/LastModifiedTime"),
        "consistent": {"true": True, "false": False}.get(consistent),
        "parameters": len(rows),
        "withValue": sum(r["value"] is not None for r in rows),
        "deviceValues": sum(r["state"] == "device" for r in rows),
        "image": image_info(by_id.get("9999", {}).get("value")),
    }
    meta["matchesProfile"] = any(
        matches_original(meta, profile) for profile in CONTROLLERS.values()
    )
    return meta, rows


def matches_original(meta, controller):
    return (
        meta["database"] == controller["database"]
        and meta["firmware"] in map(str, controller["nativeFirmwares"])
        and meta["systemRaw"] == str(controller["systemRaw"])
    )


def mapped_values(meta, rows, points):
    """Convert explicit native item/scaling pairs to unsigned Modbus words or bits."""
    if not meta["matchesProfile"] or meta["consistent"] is not True:
        return {"values": {}, "totalItems": len(rows), "omittedCount": len(rows)}
    native = {}
    for row in rows:
        key = row["item"]
        native[key] = None if key in native else row
    mapped = {}
    mapped_items = set()
    for p in points:
        if (
            p.get("nativeSchedule")
            and p.get("write")
            and p.get("liveWrite", True)
            and p.get("live", True)
        ):
            item = p["nativeSchedule"]
            row = native.get(item)
            words = (
                decode_native_day(row["value"])
                if row and row["state"] == "device"
                else None
            )
            if words is not None:
                mapped[p["id"]] = words[p["nativeWord"]]
                mapped_items.add(item)
            continue
        if (
            p.get("nativeId") is None
            or (p.get("nativeScale") is None and not p.get("nativeFormat"))
            or not p.get("write")
            or not p.get("live", True)
            or not p.get("liveWrite", True)
        ):
            continue
        row = native.get(str(p["nativeId"]))
        if not row or row.get("state") != "device":
            continue
        text = row.get("value") or ""
        if not re.fullmatch(r"[+-]?[0-9]{1,10}(?:\.[0-9]{1,8})?", text):
            continue
        if p["kind"] == "coil" and text not in ("0", "1"):
            continue
        try:
            if p.get("nativeFormat") == "weekday":
                day = int(text)
                if not 0 <= day <= 7:
                    continue
                value = Decimal((day + 1) % 8)
            elif p.get("nativeFormat") == "quarter-time":
                quarters = int(text)
                if not 0 <= quarters < 96:
                    continue
                hour, quarter = divmod(quarters, 4)
                value = Decimal(hour * 100 + quarter * 15)
            else:
                value = Decimal(text) * Decimal(str(p["nativeScale"]))
            lo, hi = Decimal(str(p["min"])), Decimal(str(p["max"]))
            step = Decimal(str(p.get("step", p["scale"])))
            raw = value / Decimal(str(p["scale"]))
            low, high = (-32768, 32767) if p.get("signed") else (0, 65535)
            if p["kind"] == "coil":
                low, high = 0, 1
            if (
                lo <= value <= hi
                and step > 0
                and not (value - lo) % step
                and raw == raw.to_integral_value()
                and low <= raw <= high
            ):
                mapped[p["id"]] = int(raw) & 0xFFFF
                mapped_items.add(row["item"])
        except (InvalidOperation, ValueError, KeyError):
            continue
    return {
        "values": mapped,
        "totalItems": len(rows),
        "omittedCount": len(rows) - len(mapped_items),
    }


def mapped_native(service, key):
    """Read an original in this active site. The service caller holds its lock."""
    if not isinstance(key, str) or not re.fullmatch(r"[a-f0-9]{64}", key):
        raise ValueError("NATIVE_FILE_FORMAT")
    archive_table(service.db)
    record = service.db.execute(
        "SELECT original FROM native_files WHERE site=? AND id=?", (service.site(), key)
    ).fetchone()
    if not record:
        raise KeyError(key)
    meta, rows = parse_original(record[0])
    if not matches_original(meta, service.controller) or meta["consistent"] is not True:
        raise ValueError("NATIVE_PROFILE_MISMATCH")
    return dict(
        firmware=int(meta["firmware"]),
        **mapped_values(meta, rows, service.configuration.points.values()),
    )


def archive_table(db):
    db.execute("""CREATE TABLE IF NOT EXISTS native_files (
        site TEXT, id TEXT, name TEXT NOT NULL, received REAL NOT NULL,
        metadata TEXT NOT NULL, original BLOB NOT NULL, comment TEXT NOT NULL DEFAULT '',
        PRIMARY KEY(site,id))""")


def site_token(site):
    return hashlib.sha256(site.encode("utf-8")).hexdigest()


def display_name(name):
    name = name.replace("\\", "/").split("/")[-1].strip()
    if not 1 <= len(name) <= 255 or any(
        ord(char) < 32 or ord(char) == 127 for char in name
    ):
        raise ValueError("NATIVE_FILENAME")
    if not name.lower().endswith(".tro_55xx"):
        raise ValueError("NATIVE_FILENAME")
    return name


def handle(handler, app, path, post):
    """POST an original, GET the list, paginated detail, mapped values or original file."""
    query = parse_qs(path.query)
    supplied_site = query.get("site", [""])[0]
    with app.lock:
        site = app.site()
        controller = app.controller
        reset = app.data_reset
        token = site_token(site)
        if (supplied_site or post) and supplied_site != token:
            return handler.reply(409, {"error": "NATIVE_SITE_CHANGED"})
        archive_table(app.db)
    tail = path.path[len(PREFIX) :]
    if post:
        if tail:
            return handler.reply(404, {"error": "NOT_FOUND"})
        if handler.headers.get_content_type() != "application/octet-stream":
            return handler.reply(415, {"error": "NATIVE_FILE_FORMAT"})
        size = int(handler.headers.get("Content-Length", "0"))
        if not 0 < size <= MAX_UPLOAD:
            return handler.reply(413, {"error": "NATIVE_FILE_SIZE"})
        name = display_name(query.get("filename", ["TROVIS.tro_55xx"])[0])
        blob = handler.rfile.read(size)
        if len(blob) != size:
            raise ValueError("NATIVE_FILE_SIZE")
        meta, _ = parse_original(blob)
        digest = hashlib.sha256(blob).hexdigest()
        with app.lock:
            if app.site() != site or app.data_reset != reset:
                return handler.reply(409, {"error": "NATIVE_SITE_CHANGED"})
            with app.db:
                cursor = app.db.execute(
                    """INSERT OR IGNORE INTO native_files (site,id,name,received,metadata,original)
                       VALUES (?,?,?,?,?,?)""",
                    (
                        site,
                        digest,
                        name,
                        time.time(),
                        json.dumps(meta),
                        sqlite3.Binary(blob),
                    ),
                )
        meta["matchesProfile"] = matches_original(meta, controller)
        return handler.reply(
            201 if cursor.rowcount else 200, {"id": digest, "metadata": meta}
        )
    if not tail:
        with app.lock:
            rows = app.db.execute(
                """SELECT id,name,received,metadata,length(original),comment
                FROM native_files WHERE site=? ORDER BY received DESC""",
                (site,),
            ).fetchall()
        return handler.reply(
            200,
            {
                "site": token,
                "files": [
                    {
                        "id": key,
                        "name": name,
                        "received": ts,
                        "bytes": size,
                        "comment": comment,
                        "metadata": native_summary(json.loads(info), controller),
                    }
                    for key, name, ts, info, size, comment in rows
                ],
            },
        )
    match = re.fullmatch(r"/([0-9a-f]{64})(?:/(file|mapped))?", tail)
    if not match:
        return handler.reply(404, {"error": "NOT_FOUND"})
    digest, action = match.groups()
    with app.lock:
        row = app.db.execute(
            "SELECT name,original FROM native_files WHERE site=? AND id=?",
            (site, digest),
        ).fetchone()
        points = list(app.configuration.points.values()) if action == "mapped" else []
    if not row:
        return handler.reply(404, {"error": "NOT_FOUND"})
    name, original = row
    if action == "file":
        return handler.send_body(
            200,
            original,
            "application/octet-stream",
            {
                "Content-Disposition": "attachment; filename*=UTF-8''"
                + quote(name, safe="")
            },
        )
    meta, rows = parse_original(original)
    meta["matchesProfile"] = matches_original(meta, controller)
    if action == "mapped":
        return handler.reply(
            200,
            {
                "id": digest,
                "name": name,
                "metadata": meta,
                **mapped_values(meta, rows, points),
            },
        )
    offset = int(query.get("offset", ["0"])[0])
    limit = int(query.get("limit", ["40"])[0])
    item = query.get("item", [""])[0]
    if (
        offset < 0
        or not 1 <= limit <= 100
        or item
        and not re.fullmatch(r"[0-9]{1,10}", item)
    ):
        raise ValueError("NATIVE_PAGE")
    if item:
        rows = [r for r in rows if r["item"] == item]
    fields = rows[offset : offset + limit]
    for field in fields:
        if field["value"] and len(field["value"]) > 160:
            field["value"] = field["value"][:160] + "…"
    return handler.reply(
        200,
        {
            "id": digest,
            "name": name,
            "metadata": meta,
            "rows": fields,
            "offset": offset,
            "total": len(rows),
        },
    )


def native_summary(meta, controller):
    return dict(meta, matchesProfile=matches_original(meta, controller))
