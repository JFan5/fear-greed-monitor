from __future__ import annotations

import os
import sys
import traceback
from pathlib import Path

from dotenv import load_dotenv

from . import state as state_mod
from .alerts import format_alert, send_email
from .fetchers import Reading, fetch_fear_and_greed, fetch_vix


def _f(name: str, default: float) -> float:
    return float(os.environ.get(name, default))


def check(reading: Reading, low: float, high: float, state: dict) -> bool:
    """Compare reading against thresholds; alert on zone transition. Returns True if alerted."""
    new_zone = state_mod.zone(reading.value, low, high)
    prev_zone = state.get(reading.name, {}).get("zone")
    state[reading.name] = {
        "zone": new_zone,
        "value": reading.value,
        "label": reading.label,
        "timestamp": reading.timestamp.isoformat(),
    }
    if new_zone == "normal" or new_zone == prev_zone:
        return False
    subject, body = format_alert(reading, new_zone, low, high)
    print(f"ALERT: {subject}")
    send_email(subject, body)
    return True


def main() -> int:
    load_dotenv()
    state_path = Path(os.environ.get("STATE_FILE", "state.json"))
    state = state_mod.load(state_path)

    fg_low, fg_high = _f("FG_LOW", 25), _f("FG_HIGH", 75)
    vix_low, vix_high = _f("VIX_LOW", 15), _f("VIX_HIGH", 25)

    failures = []
    alerts_sent = 0

    for name, fetcher, lo, hi in [
        ("fear_greed", fetch_fear_and_greed, fg_low, fg_high),
        ("vix", fetch_vix, vix_low, vix_high),
    ]:
        try:
            reading = fetcher()
            print(f"{reading.name}: {reading.value:.2f} ({reading.label}) [{reading.timestamp.date()}]")
            if check(reading, lo, hi, state):
                alerts_sent += 1
        except Exception as e:
            failures.append((name, e))
            traceback.print_exc()

    state_mod.save(state_path, state)
    print(f"Done. alerts_sent={alerts_sent} failures={len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
