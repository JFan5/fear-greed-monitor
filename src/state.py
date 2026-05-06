from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

Zone = Literal["low", "normal", "high"]


def load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError:
        return {}


def save(path: Path, state: dict) -> None:
    path.write_text(json.dumps(state, indent=2, sort_keys=True))


def zone(value: float, low: float, high: float) -> Zone:
    if value < low: return "low"
    if value > high: return "high"
    return "normal"
