---
description: Scan any repo for quantum-vulnerable crypto in code and AWS Terraform, and prioritise the fixes (no quantum code needed)
---

1. Make sure the tools are installed: run `qops --version`. If it is missing, tell the user you need to install the `quantumops` Python package, then run `pip install https://github.com/nimit708/quantumops/archive/refs/tags/v0.2.0.tar.gz`.
2. Run `qops pqc-scan --out .qops/pqc.json` from the repo root.
3. Read `.qops/pqc.json` and apply the `pqc-readiness` skill.
4. Reply with findings grouped by priority (high, medium, info), each with file and line, why it matters, and the suggested replacement. End with one sentence on overall readiness.
5. These are pattern matches. Never call a finding a confirmed vulnerability; ask the user to confirm the important ones.
