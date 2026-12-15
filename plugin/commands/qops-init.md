---
description: Set up QuantumOps in this repo (config, example circuit, GitHub Actions gate) without overwriting anything
argument-hint: "[--no-example]"
---

1. Check that the QuantumOps tools are installed: run `qops --version`. If the command is missing, stop and tell the user to install the `quantumops` package by following the Quick start section of the QuantumOps README (linked from this plugin's README), then run this command again. Do not install anything yourself.
2. Check that this is the root of a git repository. If it is not, stop and say so.
3. Run `qops init $ARGUMENTS` from the repo root. It only creates files that don't exist yet.
4. Run `qops check --out-dir .qops` once so the user sees a first report, and summarise it in two or three lines.
5. List the files that were created, then walk the user through the GitHub steps the command printed: push the files, create the `accept-regression` label, allow read and write workflow permissions, and require the status check named `check` on the default branch.
6. Do not commit, push or change GitHub settings unless the user asks you to.
