"""Two-qubit Grover search for |11>. One iteration finds it with certainty."""
from qiskit import QuantumCircuit

NAME = "grover2"
EXPECTED = {"11": 1.0}
TOLERANCE = 0.03


def build() -> QuantumCircuit:
    qc = QuantumCircuit(2, 2, name=NAME)
    qc.h([0, 1])
    # Oracle: flip the phase of |11>
    qc.cz(0, 1)
    # Diffuser: reflect about the average
    qc.h([0, 1])
    qc.x([0, 1])
    qc.cz(0, 1)
    qc.x([0, 1])
    qc.h([0, 1])
    qc.measure([0, 1], [0, 1])
    return qc
