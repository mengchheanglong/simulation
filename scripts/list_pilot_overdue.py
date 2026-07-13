#!/usr/bin/env python3
"""List calibration-pilot runs by outcome due date.

Reads optional ``pilot_tracking.json`` files under ``runs/pilot_*``.
This is a process helper, not part of the core Simulation Layer engine.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


def _parse_dt(value: str) -> datetime:
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--runs-root",
        default="runs",
        help="Directory containing pilot_* run folders (default: runs)",
    )
    parser.add_argument(
        "--as-of",
        default=None,
        help="ISO timestamp to evaluate against (default: now UTC)",
    )
    args = parser.parse_args()

    now = _parse_dt(args.as_of) if args.as_of else datetime.now(timezone.utc)
    root = Path(args.runs_root)
    rows: list[tuple[str, str, str, str]] = []

    for tracking_path in sorted(root.glob("pilot_*/pilot_tracking.json")):
        data = json.loads(tracking_path.read_text(encoding="utf-8"))
        due = _parse_dt(data["outcome_due_at"])
        grace_days = int(data.get("grace_days", 3))
        recorded = bool(data.get("outcome_recorded", False))
        decision_id = str(data.get("decision_id", "?"))
        run_dir = tracking_path.parent.as_posix()

        if recorded:
            status = "recorded"
        elif now <= due:
            status = "open"
        elif now <= due + timedelta(days=grace_days):
            status = "grace"
        else:
            status = "overdue"

        rows.append((status, decision_id, due.date().isoformat(), run_dir))

    if not rows:
        print("No pilot_tracking.json files found.")
        return 0

    width = max(len(r[3]) for r in rows)
    print(f"{'status':<10} {'decision':<10} {'due':<12} run_dir")
    for status, decision_id, due, run_dir in sorted(rows, key=lambda r: (r[0] != "overdue", r[2], r[1])):
        print(f"{status:<10} {decision_id:<10} {due:<12} {run_dir:<{width}}")

    overdue = sum(1 for r in rows if r[0] == "overdue")
    grace = sum(1 for r in rows if r[0] == "grace")
    open_count = sum(1 for r in rows if r[0] == "open")
    recorded = sum(1 for r in rows if r[0] == "recorded")
    print(
        f"\nsummary: overdue={overdue} grace={grace} open={open_count} recorded={recorded} total={len(rows)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
