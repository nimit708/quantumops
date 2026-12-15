# QuantumOps plugin

CI/CD for quantum code, plus post-quantum crypto checks for any repo.

## Commands

| Command | What it does |
|---|---|
| `/qops-init` | Sets up QuantumOps in the current repo: `qops.yaml`, an example circuit and a GitHub Actions gate. Never overwrites files. |
| `/qops-check` | Runs simulator tests, circuit metrics against the baseline and the PQC scan, then explains the result. |
| `/pqc-scan` | Scans code and AWS Terraform for quantum-vulnerable crypto (RSA, ECC, old TLS) and lists fixes by priority. Works on any repo. |
| `/qops-summary` | Drafts a summary of the latest findings and trends into `docs/` for you to review. Never publishes. |

## Before you start

The commands use the open-source `quantumops` Python package. Set it up first by following the Quick start section of the nimit708/quantumops repository on GitHub. The plugin itself never adds software to your machine. Everything runs on your machine, and nothing is sent anywhere else.

Findings are pattern matches for a human to confirm.

License: MIT
