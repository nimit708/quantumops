"""Loads qops.yaml (optional) and fills in defaults."""
from __future__ import annotations

import copy
from pathlib import Path

import yaml

PACKAGE_RULES = Path(__file__).parent / "rules" / "pqc"

DEFAULTS = {
    "circuits_dir": "circuits",  # if missing, Qiskit files with build() are found anywhere in the repo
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
    "pqc": {
        "extra_rules_dir": None,  # your own rules, added to the built-in ones
        "fail_on": "none",
        "exclude": [
            ".git", ".venv", "venv", "env", "node_modules", ".qops", ".terraform",
            "__pycache__", "dist", "build", ".tox", ".mypy_cache", ".pytest_cache",
        ],
    },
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
    cfg = _merge(DEFAULTS, user or {})
    # Exclude lists from qops.yaml add to the defaults instead of replacing them.
    user_excludes = ((user or {}).get("pqc") or {}).get("exclude") or []
    cfg["pqc"]["exclude"] = sorted(set(DEFAULTS["pqc"]["exclude"]) | set(user_excludes))
    return cfg


def rule_dirs(root: Path, cfg: dict) -> list[Path]:
    dirs = [PACKAGE_RULES]
    extra = cfg["pqc"].get("extra_rules_dir")
    if extra and (root / extra).is_dir():
        dirs.append(root / extra)
    return dirs
