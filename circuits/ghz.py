"""GHZ state: three qubits that are all 0 or all 1."""
from qiskit import QuantumCircuit

NAME = "ghz"
EXPECTED = {"000": 0.5, "111": 0.5}
TOLERANCE = 0.05


def build() -> QuantumCircuit:
    qc = QuantumCircuit(3, 3, name=NAME)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(1, 2)
    # "Refactor": an extra entangle/disentangle pair that changes nothing
    # logically but doubles the two-qubit gates. CI should catch this.
    qc.barrier()
    qc.cx(0, 2)
    qc.barrier()
    qc.cx(0, 2)
    qc.measure(range(3), range(3))
    return qc
