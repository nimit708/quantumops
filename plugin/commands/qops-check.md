---
description: Run the full QuantumOps check on this repo (simulator tests, circuit metrics vs baseline, PQC lint) and explain the result
---

1. Check that the QuantumOps command-line tool is available: run `qops --version`. If the command is missing, stop and tell the user to set up the `quantumops` Python package as described in the Quick start section of the nimit708/quantumops repository on GitHub, then run this command again. Do not set up anything yourself.
2. Run `qops check --out-dir .qops` from the repo root. Exit code 1 means the verdict is FAIL, not that the tool broke.
3. Read `.qops/report.json`. Every number you mention must come from that file. Do not re-run tools or invent figures.
4. If no circuits were found, say so and suggest `/qops-init` or adding a file with a `build()` function. The PQC results still apply.
5. Use the `circuit-review` skill for test failures and metric regressions, and the `pqc-readiness` skill for crypto findings.
6. Reply with the verdict (pass / warn / fail), the two or three findings that matter most, and the concrete next step for each. Keep it short.
