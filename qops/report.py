"""Builds the verdict, report.json and the markdown PR comment."""
from __future__ import annotations

COMMENT_MARKER = "<!-- quantumops-report -->"
ICON = {"pass": "✅", "warn": "⚠️", "fail": "❌", "ok": "✅", "improved": "🟢", "new": "🆕", "removed": "➖"}


def verdict(sim_tests: list[dict], metrics_diff: list[dict], pqc_counts: dict, pqc_fail_on: str, accepted: bool) -> tuple[str, list[str]]:
    reasons, level = [], "pass"

    failed_tests = [t["circuit"] for t in sim_tests if t["passed"] is False]
    if failed_tests:
        level = "fail"
        reasons.append(f"Simulator tests failed: {', '.join(failed_tests)}")

    fails = [m["circuit"] for m in metrics_diff if m["level"] == "fail"]
    warns = [m["circuit"] for m in metrics_diff if m["level"] == "warn"]
    if fails and not accepted:
        level = "fail"
        reasons.append(f"Metric regression above fail threshold: {', '.join(fails)}")
    elif fails and accepted:
        level = "warn" if level == "pass" else level
        reasons.append(f"Regression accepted by label: {', '.join(fails)}")
    if warns:
        level = "warn" if level == "pass" else level
        reasons.append(f"Metric regression above warn threshold: {', '.join(warns)}")

    if pqc_fail_on == "high" and pqc_counts.get("high"):
        level = "fail"
        reasons.append(f"{pqc_counts['high']} high-priority PQC finding(s)")
    elif pqc_counts.get("high") or pqc_counts.get("medium"):
        level = "warn" if level == "pass" else level
        reasons.append(f"PQC findings: {pqc_counts.get('high', 0)} high, {pqc_counts.get('medium', 0)} medium")

    return level, reasons


def _fmt_change(change: dict) -> str:
    pct = change["pct_change"]
    sign = "+" if pct > 0 else ""
    return f"{change['baseline']} → {change['current']} ({sign}{pct}%)"


def to_markdown(report: dict, max_findings: int = 15) -> str:
    v = report["verdict"]
    lines = [COMMENT_MARKER, f"## {ICON[v]} QuantumOps: {v.upper()}", ""]
    if report["reasons"]:
        lines += [f"- {r}" for r in report["reasons"]] + [""]

    lines += ["### Simulator tests"]
    if report["sim_tests"]:
        lines += ["| Circuit | TVD | Tolerance | Result |", "|---|---|---|---|"]
        for t in report["sim_tests"]:
            if t["passed"] is None:
                lines.append(f"| `{t['circuit']}` | - | - | ⏭️ skipped (no EXPECTED) |")
            else:
                lines.append(f"| `{t['circuit']}` | {t['tvd']} | {t['tolerance']} | {'✅' if t['passed'] else '❌'} |")
    else:
        lines.append("No circuits found. Add a file with a `build()` function, or run `qops init`.")

    th = report["thresholds"]
    lines += ["", f"### Circuit metrics vs baseline (warn >{th['warn_pct']}%, fail >{th['fail_pct']}%)"]
    if report["metrics_diff"]:
        lines += ["| Circuit | Depth | 2-qubit gates | Size | Width | Result |", "|---|---|---|---|---|---|"]
    else:
        lines.append("No circuits to measure.")
    for m in report["metrics_diff"]:
        if m["changes"]:
            c = m["changes"]
            cells = [_fmt_change(c[k]) if k in c else "-" for k in ("depth", "two_qubit_gates", "size", "width")]
        elif m["current"]:
            cells = [str(m["current"].get(k, "-")) for k in ("depth", "two_qubit_gates", "size", "width")]
        else:
            cells = ["-"] * 4
        lines.append(f"| `{m['circuit']}` | " + " | ".join(cells) + f" | {ICON.get(m['level'], '')} {m['level']} |")

    pc = report["pqc"]["counts"]
    lines += ["", f"### Post-quantum readiness: {pc['high']} high, {pc['medium']} medium, {pc['info']} info"]
    findings = report["pqc"]["findings"]
    if findings:
        lines += ["| Severity | Rule | Location | Fix |", "|---|---|---|---|"]
        for f in findings[:max_findings]:
            lines.append(f"| {f['severity']} | {f['title']} | `{f['file']}:{f['line']}` | {f['fix']} |")
        if len(findings) > max_findings:
            lines.append(f"\n_…and {len(findings) - max_findings} more in report.json._")
    else:
        lines.append("No findings.")

    lines += ["", "<sub>PQC findings are pattern matches for a human to confirm. Expected regression? Add the `accept-regression` label.</sub>"]
    return "\n".join(lines) + "\n"
