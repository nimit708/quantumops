---
name: circuit-review
description: Interpret QuantumOps simulator test results and circuit-metric regressions in .qops/report.json. Use when explaining why a quantum CI check passed, warned or failed.
---

# Reviewing circuit results

## What the report contains
- `sim_tests[]`: each circuit's measured distribution vs its expected one. `tvd` is the total variation distance (0 = identical, 1 = completely different). A test fails when `tvd > tolerance`.
- `metrics_diff[]`: each circuit's transpiled metrics vs the baseline from `main`: `depth`, `two_qubit_gates`, `size`, `width`, with `pct_change` and a `level` of ok / warn / fail.
- `verdict` and `accepted_regression`.

## How to explain it
- **Test failure** usually means the logic changed (wrong gate, wrong qubit order, missing measurement). Point to the circuit file and say which outcomes gained or lost probability.
- **Depth or two-qubit gate growth** matters because on real hardware every extra two-qubit gate adds noise. A 30% jump in two-qubit gates is far more serious than a 30% jump in single-qubit `size`.
- **Width change** means the circuit now needs more qubits, so check whether that was intended.
- If a regression was intended (new feature), say so and point to the `accept-regression` label.

## Rules
- Quote numbers only from the report. Never estimate hardware error rates or fidelity.
- Prefer one clear sentence per finding over a long table; the PR comment already has the table.
