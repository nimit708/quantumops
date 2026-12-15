---
description: Draft a LinkedIn post and a Medium article from recent QuantumOps runs and history
argument-hint: "[theme: pqc-cloud-devops | plugin]"
---

1. Read the QuantumOps history: `history/metrics-history.jsonl` from the `qops-data` branch if the user has it locally (for example with `git show origin/qops-data:history/metrics-history.jsonl`), otherwise the local `history/` folder. Also read the latest `.qops/report.json` if present, and `git log --oneline -20`.
2. Apply the `post-writer` skill. The theme is `$ARGUMENTS`; if empty, pick whichever of the two themes the recent history supports best.
3. Write two files in `docs/posts/`: `YYYY-MM-DD-<slug>-linkedin.md` and `YYYY-MM-DD-<slug>-medium.md`.
4. Tell the user the file names and list every `[TODO]` left in the drafts. Never publish anything.
