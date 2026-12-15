"""Runs each circuit on a seeded simulator and checks its output distribution."""
from __future__ import annotations

from qiskit import transpile
from qiskit_aer import AerSimulator

from qops.circuits import CircuitSpec


def total_variation_distance(p: dict[str, float], q: dict[str, float]) -> float:
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)


def run_sim_tests(specs: list[CircuitSpec], shots: int, seed: int) -> list[dict]:
    simulator = AerSimulator(seed_simulator=seed)
    results = []
    for spec in specs:
        if not spec.expected:
            results.append({"circuit": spec.name, "file": str(spec.path), "passed": None,
                            "skipped": "no EXPECTED distribution defined"})
            continue
        circuit = transpile(spec.build(), simulator, seed_transpiler=seed)
        counts = simulator.run(circuit, shots=shots).result().get_counts()
        measured = {k: v / shots for k, v in sorted(counts.items())}
        tvd = total_variation_distance(measured, spec.expected)
        results.append(
            {
                "circuit": spec.name,
                "file": str(spec.path),
                "shots": shots,
                "expected": spec.expected,
                "measured": {k: round(v, 4) for k, v in measured.items()},
                "tvd": round(tvd, 4),
                "tolerance": spec.tolerance,
                "passed": tvd <= spec.tolerance,
            }
        )
    return results
