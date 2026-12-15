---
description: Scan any repo for quantum-vulnerable crypto in code and AWS Terraform, and prioritise the fixes (no quantum code needed)
---

1. Check that the QuantumOps tools are installed: run `qops --version`. If the command is missing, stop and tell the user to install the `quantumops` package by following the Quick start section of the QuantumOps README (linked from this plugin's README), then run this command again. Do not install anything yourself.
2. Run `qops pqc-scan --out .qops/pqc.json` from the repo root.
3. Read `.qops/pqc.json` and apply the `pqc-readiness` skill.
4. Reply with findings grouped by priority (high, medium, info), each with file and line, why it matters, and the suggested replacement. End with one sentence on overall readiness.
5. These are pattern matches. Never call a finding a confirmed vulnerability; ask the user to confirm the important ones.
