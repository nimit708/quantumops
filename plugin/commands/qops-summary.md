---
description: Draft a summary write-up of the latest QuantumOps findings and recent trends for you to review
---

1. Read the latest `.qops/report.json`. If it doesn't exist, tell the user to run `/qops-check` first and stop.
2. If available, also read the QuantumOps history: `history/metrics-history.jsonl` from the `qops-data` branch if the user has it locally (for example with `git show origin/qops-data:history/metrics-history.jsonl`), otherwise the local `history/` folder.
3. Apply the `summary-writer` skill and write the summary as a Markdown file in the `docs` folder, named qops-summary followed by today's date. Do not overwrite an existing file; add a suffix instead.
4. Tell the user the file name and list anything marked `[TODO]`. Never publish, post or send the summary anywhere.
