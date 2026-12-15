---
description: Scan any repo for quantum-vulnerable crypto in code and AWS Terraform, and prioritise the fixes (no quantum code needed)
---

1. Check that the QuantumOps command-line tool is available: run `qops --version`. If the command is missing, stop and tell the user to set up the `quantumops` Python package as described in the Quick start section of the nimit708/quantumops repository on GitHub, then run this command again. Do not set up anything yourself.
2. Run `qops pqc-scan --out .qops/pqc.json` from the repo root.
3. Read `.qops/pqc.json` and apply the `pqc-readiness` skill.
4. Reply with findings grouped by priority (high, medium, info), each with file and line, why it matters, and the suggested replacement. End with one sentence on overall readiness.
5. These are pattern matches. Never call a finding a confirmed vulnerability; ask the user to confirm the important ones.
