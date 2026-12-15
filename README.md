# QuantumOps

CI/CD for quantum code, with post-quantum crypto checks for your code and AWS Terraform.

- **Every push:** runs Qiskit circuits on a seeded simulator, measures each circuit after transpiling, and scans for quantum-vulnerable crypto.
- **Every pull request:** compares circuit metrics with `main`'s baseline, posts one PR comment (updated on each push) and sets a pass / warn / fail check.
- **Every merge to main:** the reviewed numbers become the new baseline, and a history line is added for trend data. Both live on the `qops-data` branch, so the bot never pushes to the protected `main`.
- **Claude plugin:** `/qops-check`, `/pqc-scan` and `/draft-post` explain runs locally and draft LinkedIn and Medium posts.

Python tools decide pass or fail. Claude only explains and writes.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m qops check          # full run, writes .qops/report.json and report.md
python -m qops pqc-scan       # crypto + AWS Terraform only
python -m pytest -q           # unit tests for the lint and the gate
```

## Add a circuit

Drop a file in `circuits/` that defines:

```python
NAME = "my_circuit"
EXPECTED = {"00": 0.5, "11": 0.5}   # outcome -> probability
TOLERANCE = 0.05                    # max total variation distance

def build() -> QuantumCircuit: ...
```

## How the gate decides

| Result | When |
|---|---|
| fail | a simulator test misses its expected distribution, or a metric grows more than `fail_pct` (default 25%) |
| warn | a metric grows more than `warn_pct` (10%), a regression was accepted, or there are high/medium PQC findings |
| pass | none of the above |

Metrics: transpiled `depth`, `two_qubit_gates`, `size` and `width` on a fixed simulated 5-qubit backend. Two-qubit gates matter most, because they are the noisiest on real hardware.

Expected regression? Add the `accept-regression` label to the PR. This downgrades metric failures to warnings; failing simulator tests still fail.

PQC findings only warn in v1. Set `pqc.fail_on: high` in `qops.yaml` to make high findings block merges.

## PQC rules

Rules live in `rules/pqc/*.yaml`:

- **Code:** RSA/EC key generation, RSA/ECDSA signing, committed private keys, TLS 1.0/1.1, RSA SSH keys, RS/ES JWTs.
- **AWS Terraform:** KMS keys with RSA/ECC specs (signing keys are high priority; `ML_DSA_*` keys pass), load balancer TLS policies that allow TLS 1.0/1.1 or lack TLS 1.3, CloudFront and API Gateway minimum TLS, ACM certificate key type, `tls_private_key`.

`examples/` holds deliberately vulnerable files so the demo always has findings. Delete it in a real project.

These are pattern matches: a human confirms each finding.

## Set up on GitHub

1. Push this repo to GitHub and create a label named `accept-regression`.
2. Protect `main` and require the `check` status (from **QuantumOps CI**). The check runs on every pull request, so docs-only PRs can merge too.
3. Under **Settings → Actions → General → Workflow permissions**, allow **Read and write**, so the baseline workflow can update `qops-data`.

## Use as a Claude plugin

This repo is also a plugin marketplace. In Claude Code:

```
/plugin marketplace add <your-github-user>/quantumops
/plugin install quantumops@quantumops
```

Then run `/qops-check`, `/pqc-scan` or `/draft-post pqc-cloud-devops`.

## Roadmap (v2)

- Live AWS scan: nightly, read-only OIDC role, drift against Terraform
- Real quantum hardware runs behind approval and a budget
- Azure rules (Bicep and azurerm Terraform)
- CBOM (crypto inventory) export
