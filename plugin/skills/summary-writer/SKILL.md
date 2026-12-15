---
name: summary-writer
description: Turn a QuantumOps report and history into a clear markdown summary of the findings for the user to review. Use with /qops-summary.
---

# Writing a QuantumOps summary

## Structure
1. **Verdict:** pass, warn or fail, and the one-sentence reason.
2. **Quantum checks:** simulator test results, then circuit metric changes against the baseline. Lead with two-qubit gate and depth changes, because they matter most on real hardware.
3. **Post-quantum readiness:** findings grouped by priority (high, medium, info), each with file and line and the suggested fix.
4. **Trends:** if history is available, how depth, two-qubit gates and PQC finding counts moved over recent runs.
5. **Next steps:** at most five concrete actions, most important first.

## Rules
- Every number comes from the report or history files. If one is missing, write `[TODO: number]`.
- PQC findings are pattern matches: say "likely" and ask for a human to confirm.
- No hype: never claim quantum computers can break encryption today.
- Never copy secret values, private keys, tokens or internal hostnames into the summary, even if a finding points at them. Name the file and line instead.
- Plain English, short sentences, neutral tone. The summary is for the user to review; it is never published by the plugin.
