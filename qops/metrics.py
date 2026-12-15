"""Transpiles each circuit to a fixed simulated backend and records its cost."""
from __future__ import annotations

from qiskit import transpile
from qiskit.providers.fake_provider import GenericBackendV2

from qops.circuits import CircuitSpec

NON_GATES = {"measure", "barrier", "reset", "delay"}


def make_backend(cfg: dict) -> GenericBackendV2:
    return GenericBackendV2(num_qubits=cfg["backend_qubits"], seed=cfg["backend_seed"])


def circuit_metrics(specs: list[CircuitSpec], cfg: dict) -> dict[str, dict]:
    backend = make_backend(cfg)
    out = {}
    for spec in specs:
        tqc = transpile(
            spec.build(),
            backend=backend,
            optimization_level=cfg["optimization_level"],
            seed_transpiler=cfg["seed_transpiler"],
        )
        two_qubit = 0
        active = set()
        for inst in tqc.data:
            if inst.operation.name in NON_GATES:
                continue
            active.update(tqc.find_bit(q).index for q in inst.qubits)
            if len(inst.qubits) == 2:
                two_qubit += 1
        out[spec.name] = {
            "depth": tqc.depth(),
            "two_qubit_gates": two_qubit,
            "size": tqc.size(),
            "width": len(active),
        }
    return out
