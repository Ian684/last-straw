"""Strict scenario loading and validation."""

from __future__ import annotations

import json
import os
import re
import stat
from pathlib import Path
from typing import Any


MAX_FILE_BYTES = 256 * 1024
MAX_VALUE = 10**12
MAX_ITEMS = 100
_SCENARIO_KEYS = {"schema_version", "id", "title", "baseline", "capacity", "items"}
_ITEM_KEYS = {"id", "label", "weight", "removal_cost"}
_ID_PATTERN = re.compile(r"[a-z][a-z0-9-]{0,39}", re.ASCII)
_BUNDLED_IDS = ("budget", "control", "server", "time")


def _duplicate_rejecting_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON number is not allowed: {value}")


def _check_json_depth(text: str, limit: int = 64) -> None:
    depth = 0
    in_string = False
    escaped = False
    for char in text:
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in "[{":
            depth += 1
            if depth > limit:
                raise ValueError(f"JSON nesting exceeds {limit} levels")
        elif char in "]}":
            depth -= 1


def _validate_id(value: Any, field: str) -> str:
    if not isinstance(value, str) or _ID_PATTERN.fullmatch(value) is None:
        raise ValueError(
            f"{field} must match ASCII [a-z][a-z0-9-]{{0,39}}"
        )
    return value


def _validate_label(value: Any, field: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")
    if not 1 <= len(value) <= 160 or not value.strip():
        raise ValueError(f"{field} must contain 1..160 non-blank characters")
    if any(ord(char) < 32 or ord(char) == 127 for char in value):
        raise ValueError(f"{field} must not contain ASCII control characters")
    if any(0xD800 <= ord(char) <= 0xDFFF for char in value):
        raise ValueError(f"{field} must not contain unpaired surrogates")
    return value


def _validate_integer(value: Any, field: str, minimum: int, maximum: int) -> int:
    if type(value) is not int:
        raise ValueError(f"{field} must be an integer")
    if not minimum <= value <= maximum:
        raise ValueError(f"{field} must be between {minimum} and {maximum}")
    return value


def validate_scenario(obj: Any) -> dict[str, Any]:
    """Validate a scenario and return a defensive copy in canonical key order."""
    if not isinstance(obj, dict):
        raise ValueError("scenario must be a JSON object")
    if any(not isinstance(key, str) for key in obj):
        raise ValueError("scenario keys must be strings")
    if set(obj) != _SCENARIO_KEYS:
        missing = sorted(_SCENARIO_KEYS - set(obj))
        unknown = sorted(set(obj) - _SCENARIO_KEYS)
        details = []
        if missing:
            details.append(f"missing keys: {', '.join(missing)}")
        if unknown:
            details.append(f"unknown keys: {', '.join(unknown)}")
        raise ValueError("scenario has invalid keys (" + "; ".join(details) + ")")

    version = _validate_integer(obj["schema_version"], "schema_version", 1, 1)
    scenario_id = _validate_id(obj["id"], "id")
    title = _validate_label(obj["title"], "title")
    baseline = _validate_integer(obj["baseline"], "baseline", 0, MAX_VALUE)
    capacity = _validate_integer(obj["capacity"], "capacity", 0, MAX_VALUE)
    source_items = obj["items"]
    if not isinstance(source_items, list):
        raise ValueError("items must be a list")
    if len(source_items) > MAX_ITEMS:
        raise ValueError(f"items must contain at most {MAX_ITEMS} entries")

    items = []
    seen_ids: set[str] = set()
    for index, item in enumerate(source_items):
        prefix = f"items[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"{prefix} must be an object")
        if any(not isinstance(key, str) for key in item):
            raise ValueError(f"{prefix} keys must be strings")
        if set(item) != _ITEM_KEYS:
            missing = sorted(_ITEM_KEYS - set(item))
            unknown = sorted(set(item) - _ITEM_KEYS)
            details = []
            if missing:
                details.append(f"missing keys: {', '.join(missing)}")
            if unknown:
                details.append(f"unknown keys: {', '.join(unknown)}")
            raise ValueError(
                f"{prefix} has invalid keys (" + "; ".join(details) + ")"
            )
        item_id = _validate_id(item["id"], f"{prefix}.id")
        if item_id in seen_ids:
            raise ValueError(f"duplicate item id: {item_id!r}")
        seen_ids.add(item_id)
        items.append(
            {
                "id": item_id,
                "label": _validate_label(item["label"], f"{prefix}.label"),
                "weight": _validate_integer(
                    item["weight"], f"{prefix}.weight", 0, MAX_VALUE
                ),
                "removal_cost": _validate_integer(
                    item["removal_cost"],
                    f"{prefix}.removal_cost",
                    0,
                    MAX_VALUE,
                ),
            }
        )

    return {
        "schema_version": version,
        "id": scenario_id,
        "title": title,
        "baseline": baseline,
        "capacity": capacity,
        "items": items,
    }


def bundled_scenario_ids() -> tuple[str, ...]:
    """Return the sorted identifiers of bundled scenarios."""
    return tuple(sorted(_BUNDLED_IDS))


def load_scenario(path: str | os.PathLike[str]) -> dict[str, Any]:
    """Load a bundled scenario or a bounded UTF-8 JSON file."""
    if isinstance(path, str) and path in _BUNDLED_IDS:
        source = Path(__file__).resolve().parent.parent / "examples" / f"{path}.json"
    else:
        source = Path(path)

    try:
        metadata = source.stat()
    except OSError:
        raise
    if not stat.S_ISREG(metadata.st_mode):
        raise ValueError(f"scenario path is not a regular file: {source}")
    if metadata.st_size > MAX_FILE_BYTES:
        raise ValueError(f"scenario file exceeds {MAX_FILE_BYTES} bytes")
    with source.open("rb") as stream:
        raw = stream.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        raise ValueError(f"scenario file exceeds {MAX_FILE_BYTES} bytes")

    try:
        text = raw.decode("utf-8-sig")
        _check_json_depth(text)
        parsed = json.loads(
            text,
            object_pairs_hook=_duplicate_rejecting_object,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError(f"invalid scenario JSON: {exc}") from exc
    return validate_scenario(parsed)
