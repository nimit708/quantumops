# QuantumOps

CI/CD for quantum code, with post-quantum crypto checks for your code and AWS Terraform.

Use it three ways: as a **Python CLI** (`qops`), as a **GitHub Actions gate** on pull requests, and as a **Claude plugin** that explains results and drafts summaries for you to review. The crypto scan works on any repo, with or without quantum code.

- **Every push:** runs Qiskit circuits on a seeded simulator, measures each circuit after transpiling, and scans for quantum-vulnerable crypto.
- **Every pull request:** compares circuit metrics with `main`'s baseline, posts one PR comment (updated on each push) and sets a pass / warn / fail check.
- **Every merge to main:** the reviewed numbers become the new baseline, and a history line is added for trend data. Both live on the `qops-data` branch, so the bot never pushes to the protected `main`.
- **Claude plugin:** `/qops-check`, `/pqc-scan` and `/qops-summary` explain runs locally and draft a summary write-up for you to review.

Python tools decide pass or fail. Claude only explains and writes.

## Quick start (any repo)

```bash
pip install https://github.com/nimit708/quantumops/archive/refs/tags/v0.2.0.tar.gz

qops pqc-scan          # crypto + AWS Terraform scan, works on any repo
qops init              # adds qops.yaml, an example circuit and the GitHub Actions gate
qops check             # sim tests + circuit metrics vs baseline + PQC scan
```

`qops init` never overwrites existing files. Then on GitHub: push, create an `accept-regression` label, allow read and write workflow permissions, and require the status check named `check` on your default branch.

Circuits are found in `circuits/`, or anywhere in the repo if that folder doesn't exist (any `.py` file that imports qiskit and defines `build()`; `test_*` files are skipped). A circuit without `EXPECTED` is still measured, but its simulator test is skipped.

## Developing QuantumOps itself

```bash
pip install -r requirements.txt && pip install --no-deps -e .
python -m pytest -q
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

Built-in rules live in `qops/rules/pqc/*.yaml` (add your own with `pqc.extra_rules_dir` in `qops.yaml`):

- **Code:** RSA/EC key generation, RSA/ECDSA signing, committed private keys, TLS 1.0/1.1, RSA SSH keys, RS/ES JWTs.
- **AWS Terraform:** KMS keys with RSA/ECC specs (signing keys are high priority; `ML_DSA_*` keys pass), load balancer TLS policies that allow TLS 1.0/1.1 or lack TLS 1.3, CloudFront and API Gateway minimum TLS, ACM certificate key type, `tls_private_key`.

`examples/` holds deliberately vulnerable files so the demo always has findings. Delete it in a real project.

These are pattern matches: a human confirms each finding.

## Set up on GitHub

1. Push this repo to GitHub and create a label named `accept-regression`.
2. Protect `main` and require the `check` status (from **QuantumOps CI**). The check runs on every pull request, so docs-only PRs can merge too.
3. Under **Settings → Actions → General → Workflow permissions**, allow **Read and write**, so the baseline workflow can update `qops-data`.

## Use as a Claude plugin

The plugin lives in `plugin/` (Markdown commands and skills only), and this repo is also its marketplace. In Claude Code:

```
/plugin marketplace add <your-github-user>/quantumops
/plugin install quantumops@quantumops
```

Then, in any repo:

- `/qops-init`: set up QuantumOps and the GitHub Actions gate
- `/qops-check`: run everything locally and explain the result
- `/pqc-scan`: crypto and AWS Terraform scan only
- `/qops-summary`: draft a summary write-up of the findings for you to review

Install the `quantumops` package first (see Quick start); the plugin never installs anything itself. Everything runs on your machine; nothing is published.

## Roadmap (v2)

- Live AWS scan: nightly, read-only OIDC role, drift against Terraform
- Real quantum hardware runs behind approval and a budget
- Azure rules (Bicep and azurerm Terraform)
- CBOM (crypto inventory) export
