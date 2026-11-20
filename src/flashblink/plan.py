"""Informational local trial tracking; not a subscription enforcement system."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TRIAL_DAYS = 30
MONTHLY_PRICE_USD = 359


def _state_path() -> Path:
    configured = os.environ.get("FLASHBLINK_STATE_PATH")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".flashblink" / "state.json"


def plan_status(now: datetime | None = None) -> dict[str, Any]:
    """Return local trial/price display state. Not secure or server-authoritative."""
    now = now or datetime.now(timezone.utc)
    path = _state_path()
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
        started = datetime.fromisoformat(state["trial_started_at"])
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
    except (FileNotFoundError, OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
        started = now
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps({"trial_started_at": started.isoformat()}, indent=2),
                encoding="utf-8",
            )
        except OSError:
            # Still allow app use if the user's home directory is read-only.
            pass

    elapsed = max(0, (now - started).days)
    remaining = max(0, TRIAL_DAYS - elapsed)
    if remaining:
        message = f"Free trial: {remaining} day(s) remaining (30 days total)."
    else:
        message = (
            f"Trial ended. Proposed plan: ${MONTHLY_PRICE_USD}/month. "
            "This starter does not process payments or enforce subscriptions."
        )
    return {"trial_days_remaining": remaining, "trial_ended": remaining == 0, "message": message}
