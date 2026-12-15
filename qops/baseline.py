"""Compares current circuit metrics with the baseline from main."""
from __future__ import annotations

import json
from pathlib import Path


def load_baseline(path: Path) -> dict | None:
    if not path.exists():
        return None
    return json.loads(path.read_text()).get("circuits", {})


def compare(current: dict, baseline: dict | None, metrics: list[str], warn_pct: float, fail_pct: float) -> list[dict]:
    rows = []
    if baseline is None:
        for name, values in current.items():
            rows.append({"circuit": name, "level": "new", "changes": {}, "current": values})
        return rows

    for name, values in current.items():
        base = baseline.get(name)
        if base is None:
            rows.append({"circuit": name, "level": "new", "changes": {}, "current": values})
            continue
        changes, level = {}, "ok"
        for metric in metrics:
            old, new = base.get(metric), values.get(metric)
            if old is None or new is None:
                continue
            if old == 0:
                pct = 0.0 if new == 0 else 100.0
            else:
                pct = (new - old) / old * 100
            changes[metric] = {"baseline": old, "current": new, "pct_change": round(pct, 1)}
            if pct > fail_pct:
                level = "fail"
            elif pct > warn_pct and level != "fail":
                level = "warn"
        improved = level == "ok" and any(c["pct_change"] < 0 for c in changes.values())
        rows.append({"circuit": name, "level": "improved" if improved else level, "changes": changes, "current": values})

    for name in baseline:
        if name not in current:
            rows.append({"circuit": name, "level": "removed", "changes": {}, "current": None})
    return rows
