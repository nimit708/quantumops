"""Loads qops.yaml and fills in defaults."""
from __future__ import annotations

import copy
from pathlib import Path

import yaml

DEFAULTS = {
    "circuits_dir": "circuits",
    "simulation": {"shots": 4000, "seed": 1234},
    "transpile": {
        "backend_qubits": 5,
        "backend_seed": 42,
        "optimization_level": 1,
        "seed_transpiler": 42,
    },
    "baseline": {
        "path": "baselines/metrics.json",
        "metrics": ["depth", "two_qubit_gates", "size", "width"],
        "warn_pct": 10,
        "fail_pct": 25,
    },
    "pqc": {"rules_dir": "rules/pqc", "fail_on": "none", "exclude": [".git"]},
}


def _merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


def load_config(root: Path) -> dict:
    path = root / "qops.yaml"
    user = yaml.safe_load(path.read_text()) if path.exists() else {}
    return _merge(DEFAULTS, user or {})
