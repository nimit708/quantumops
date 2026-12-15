"""Discovers circuit modules. Each module defines NAME, EXPECTED, TOLERANCE and build()."""
from __future__ import annotations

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
    expected: dict[str, float]
    tolerance: float


def discover(circuits_dir: Path) -> list[CircuitSpec]:
    specs = []
    for path in sorted(circuits_dir.glob("*.py")):
        if path.name.startswith("_"):
            continue
        # Compile from source every time (no .pyc cache), so a quick local edit is never missed.
        module = types.ModuleType(f"qops_circuit_{path.stem}")
        module.__file__ = str(path)
        exec(compile(path.read_text(), str(path), "exec"), module.__dict__)
        if not hasattr(module, "build"):
            continue
        specs.append(
            CircuitSpec(
                name=getattr(module, "NAME", path.stem),
                path=path,
                build=module.build,
                expected=getattr(module, "EXPECTED", {}),
                tolerance=float(getattr(module, "TOLERANCE", 0.05)),
            )
        )
    return specs
