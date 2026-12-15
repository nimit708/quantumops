---
description: Set up QuantumOps in this repo (config, example circuit, GitHub Actions gate) without overwriting anything
---

1. Check that the QuantumOps command-line tool is available: run `qops --version`. If the command is missing, stop and tell the user to set up the `quantumops` Python package as described in the Quick start section of the nimit708/quantumops repository on GitHub, then run this command again. Do not set up anything yourself.
2. Check that this is the root of a git repository. If it is not, stop and say so.
3. Run `qops init` from the repo root (add `--no-example` if the user doesn't want the example circuit). It only creates files that don't exist yet.
4. Run `qops check --out-dir .qops` once so the user sees a first report, and summarise it in two or three lines.
5. List the files that were created, then walk the user through the GitHub steps the command printed: push the files, create the `accept-regression` label, allow read and write workflow permissions, and require the status check named `check` on the default branch.
6. Do not commit, push or change GitHub settings unless the user asks you to.
