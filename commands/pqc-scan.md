---
description: Scan the repo for quantum-vulnerable crypto in code and AWS Terraform, and prioritise the fixes
---

1. Run `python -m qops pqc-scan --out .qops/pqc.json` from the repo root.
2. Read `.qops/pqc.json` and apply the `pqc-readiness` skill.
3. Reply with findings grouped by priority (high, medium, info), each with file and line, why it matters, and the suggested replacement. End with one sentence on overall readiness.
4. Never claim a finding is a confirmed vulnerability: these are pattern matches that need a human to confirm.
