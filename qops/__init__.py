"""QuantumOps: CI/CD checks for quantum code and post-quantum crypto readiness."""

__version__ = "0.2.0"

# What `qops init` puts in a new repo's workflows, so CI uses the same release.
INSTALL_SPEC = f"quantumops @ git+https://github.com/nimit708/quantumops@v{__version__}"
