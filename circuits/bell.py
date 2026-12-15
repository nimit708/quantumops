"""Bell state: two entangled qubits that always agree."""
from qiskit import QuantumCircuit

NAME = "bell"
EXPECTED = {"00": 0.5, "11": 0.5}
TOLERANCE = 0.05  # max total variation distance


def build() -> QuantumCircuit:
    qc = QuantumCircuit(2, 2, name=NAME)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure([0, 1], [0, 1])
    return qc
