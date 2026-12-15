"""Finds circuit modules.

A circuit module defines build() -> QuantumCircuit. Optional: NAME, EXPECTED
(outcome -> probability) and TOLERANCE. Without EXPECTED the circuit is still
measured, but its simulator test is skipped.

Modules come from `circuits_dir` if it exists. Otherwise QuantumOps searches the
repo for .py files that mention qiskit and define build().
"""
from __future__ import annotations

import os
import types
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from qiskit import QuantumCircuit


@dataclass
class CircuitSpec:
    name: str
    path: Path
    build: Callable[[], QuantumCircuit]
    expected: dict[str, float] | None
    tolerance: float


def _candidate_files(root: Path, circuits_dir: str, exclude: list[str]) -> list[Path]:
    folder = root / circuits_dir
    if folder.is_dir():
        return sorted(p for p in folder.glob("*.py") if not p.name.startswith("_"))
    excluded = set(exclude)
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in excluded and not d.startswith(".")]
        for filename in filenames:
            if not filename.endswith(".py") or filename.startswith(("_", "test_")):
                continue
            path = Path(dirpath) / filename
            text = path.read_text(errors="ignore")
            if "qiskit" in text and "def build(" in text:
                found.append(path)
    return sorted(found)


def _load(path: Path):
    # Compile from source every time (no .pyc cache), so a quick local edit is never missed.
    module = types.ModuleType(f"qops_circuit_{path.stem}")
    module.__file__ = str(path)
    exec(compile(path.read_text(), str(path), "exec"), module.__dict__)
    return module


def discover(root: Path, circuits_dir: str, exclude: list[str]) -> list[CircuitSpec]:
    specs, seen = [], set()
    for path in _candidate_files(root, circuits_dir, exclude):
        module = _load(path)
        if not callable(getattr(module, "build", None)):
            continue
        name = getattr(module, "NAME", path.stem)
        if name in seen:  # keep names unique for the baseline
            name = str(path.relative_to(root).with_suffix("")).replace(os.sep, ".")
        seen.add(name)
        specs.append(
            CircuitSpec(
                name=name,
                path=path.relative_to(root),
                build=module.build,
                expected=getattr(module, "EXPECTED", None),
                tolerance=float(getattr(module, "TOLERANCE", 0.05)),
            )
        )
    return specs
