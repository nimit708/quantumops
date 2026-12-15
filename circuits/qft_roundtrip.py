"""QFT followed by its inverse must return the input state |101>."""
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFTGate

NAME = "qft_roundtrip"
EXPECTED = {"101": 1.0}
TOLERANCE = 0.03


def build() -> QuantumCircuit:
    qc = QuantumCircuit(3, 3, name=NAME)
    qc.x([0, 2])  # prepare |101> (Qiskit reads bitstrings right to left)
    qft = QFTGate(3)
    qc.append(qft, [0, 1, 2])
    qc.append(qft.inverse(), [0, 1, 2])
    qc.measure(range(3), range(3))
    return qc
