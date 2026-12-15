# QuantumOps plugin

CI/CD for quantum code, plus post-quantum crypto checks for any repo.

## Install

In Claude Code:

```
/plugin install quantumops --marketplace nimit708/quantumops
```

## Commands

| Command | What it does |
|---|---|
| `/qops-init` | Sets up QuantumOps in the current repo: `qops.yaml`, an example circuit and a GitHub Actions gate. Never overwrites files. |
| `/qops-check` | Runs simulator tests, circuit metrics against the baseline and the PQC scan, then explains the result. |
| `/pqc-scan` | Scans code and AWS Terraform for quantum-vulnerable crypto (RSA, ECC, old TLS) and lists fixes by priority. Works on any repo. |
| `/qops-summary` | Drafts a summary write-up of the latest findings and trends into `docs/` for you to review. Never publishes. |

The commands use the open-source `quantumops` Python package. Install it first by following https://github.com/nimit708/quantumops#quick-start-any-repo. The plugin never installs anything itself. Everything runs on your machine; nothing is sent anywhere else.

Findings are pattern matches for a human to confirm.

License: MIT
