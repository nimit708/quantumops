"""Example QuantumOps circuit: a Bell state. Copy this pattern for your own circuits."""
from qiskit import QuantumCircuit

NAME = "example_bell"
EXPECTED = {"00": 0.5, "11": 0.5}  # outcome -> probability (optional: omit to skip the simulator test)
TOLERANCE = 0.05                   # max total variation distance


def build() -> QuantumCircuit:
    qc = QuantumCircuit(2, 2, name=NAME)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure([0, 1], [0, 1])
    return qc
