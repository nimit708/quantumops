---
description: Run the full QuantumOps check locally (simulator tests, circuit metrics vs baseline, PQC lint) and explain the result
---

1. Run `python -m qops check --out-dir .qops` from the repo root. If `qiskit` is missing, tell the user to run `pip install -r requirements.txt` and stop.
2. Read `.qops/report.json`. Do not re-run tools or invent numbers: every figure you mention must come from that file.
3. Use the `circuit-review` skill to explain test failures and metric regressions, and the `pqc-readiness` skill for crypto findings.
4. Reply with: the verdict (pass / warn / fail), the two or three findings that matter most, and the concrete next step for each. Keep it short.
