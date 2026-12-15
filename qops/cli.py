"""Command line: python -m qops {check,pqc-scan,update-baseline}."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
from pathlib import Path

from qops import INSTALL_SPEC, __version__
from qops.config import load_config, rule_dirs

TEMPLATES = Path(__file__).parent / "templates"


def _write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


def _pqc(root: Path, cfg: dict) -> dict:
    from qops.pqc_lint import load_rules, scan, summarise

    findings = scan(root, load_rules(rule_dirs(root, cfg)), cfg["pqc"]["exclude"])
    return {"counts": summarise(findings), "findings": findings}


def _git_commit(root: Path) -> str | None:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=root, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except Exception:
        return os.environ.get("GITHUB_SHA", "")[:7] or None


def cmd_check(args) -> int:
    from qops.baseline import compare, load_baseline
    from qops.circuits import discover
    from qops.metrics import circuit_metrics
    from qops.report import to_markdown, verdict
    from qops.sim_tests import run_sim_tests

    root, cfg = Path(args.root).resolve(), load_config(Path(args.root).resolve())
    specs = discover(root, cfg["circuits_dir"], cfg["pqc"]["exclude"])
    sim = run_sim_tests(specs, cfg["simulation"]["shots"], cfg["simulation"]["seed"])
    current = circuit_metrics(specs, cfg["transpile"])

    b = cfg["baseline"]
    baseline_path = Path(args.baseline) if args.baseline else root / b["path"]
    diff = compare(current, load_baseline(baseline_path), b["metrics"], b["warn_pct"], b["fail_pct"])
    pqc = _pqc(root, cfg)

    accepted = args.accept_regression or os.environ.get("QOPS_ACCEPT_REGRESSION") == "true"
    level, reasons = verdict(sim, diff, pqc["counts"], cfg["pqc"]["fail_on"], accepted)
    report = {
        "verdict": level,
        "reasons": reasons,
        "accepted_regression": accepted,
        "commit": _git_commit(root),
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "thresholds": {"warn_pct": b["warn_pct"], "fail_pct": b["fail_pct"]},
        "sim_tests": sim,
        "metrics": current,
        "metrics_diff": diff,
        "pqc": pqc,
    }
    out = Path(args.out_dir)
    _write_json(out / "report.json", report)
    (out / "report.md").write_text(to_markdown(report))
    print(to_markdown(report))
    return 1 if level == "fail" else 0


def cmd_pqc_scan(args) -> int:
    root = Path(args.root).resolve()
    result = _pqc(root, load_config(root))
    _write_json(Path(args.out), result)
    c = result["counts"]
    print(f"PQC findings: {c['high']} high, {c['medium']} medium, {c['info']} info")
    for f in result["findings"]:
        print(f"  [{f['severity']}] {f['file']}:{f['line']}  {f['title']}")
    return 0


def cmd_update_baseline(args) -> int:
    import qiskit

    from qops.circuits import discover
    from qops.metrics import circuit_metrics

    root = Path(args.root).resolve()
    cfg = load_config(root)
    current = circuit_metrics(discover(root, cfg["circuits_dir"], cfg["pqc"]["exclude"]), cfg["transpile"])
    commit = _git_commit(root)
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    _write_json(
        root / cfg["baseline"]["path"],
        {"updated_at": now, "commit": commit, "qiskit": qiskit.__version__, "transpile": cfg["transpile"], "circuits": current},
    )
    pqc = _pqc(root, cfg)
    history = root / "history" / "metrics-history.jsonl"
    history.parent.mkdir(exist_ok=True)
    with history.open("a") as fh:
        fh.write(json.dumps({"at": now, "commit": commit, "circuits": current, "pqc": pqc["counts"]}) + "\n")
    print(f"Baseline updated for {len(current)} circuits; history appended.")
    return 0


def cmd_init(args) -> int:
    """Adds QuantumOps to the current repo without overwriting anything."""
    root = Path(args.root).resolve()
    plan = [
        ("qops.yaml", root / "qops.yaml"),
        ("example_bell.py", root / "circuits" / "example_bell.py"),
        ("workflows/quantumops-ci.yml", root / ".github" / "workflows" / "quantumops-ci.yml"),
        ("workflows/quantumops-baseline.yml", root / ".github" / "workflows" / "quantumops-baseline.yml"),
    ]
    if args.no_example:
        plan = [p for p in plan if p[0] != "example_bell.py"]
    for template, target in plan:
        rel = target.relative_to(root)
        if target.exists():
            print(f"  skip    {rel} (already exists)")
            continue
        text = (TEMPLATES / template).read_text().replace("{{QOPS_INSTALL_SPEC}}", INSTALL_SPEC)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        print(f"  create  {rel}")
    gitignore = root / ".gitignore"
    existing = gitignore.read_text() if gitignore.exists() else ""
    if ".qops/" not in existing:
        gitignore.write_text(existing + ("" if existing.endswith("\n") or not existing else "\n") + ".qops/\n")
        print("  update  .gitignore (.qops/)")
    print(
        "\nNext steps on GitHub:\n"
        "  1. Push these files.\n"
        "  2. Create a label named accept-regression.\n"
        "  3. Settings > Actions > General > Workflow permissions: Read and write.\n"
        "  4. Protect your default branch and require the status check named: check\n"
    )
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="qops", description="QuantumOps checks")
    parser.add_argument("--root", default=".", help="repo root (default: current directory)")
    parser.add_argument("--version", action="version", version=f"quantumops {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("check", help="sim tests + metrics vs baseline + PQC lint")
    p.add_argument("--baseline", help="baseline file to compare with (CI passes main's copy)")
    p.add_argument("--out-dir", default=".qops")
    p.add_argument("--accept-regression", action="store_true")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("pqc-scan", help="PQC lint only")
    p.add_argument("--out", default=".qops/pqc.json")
    p.set_defaults(func=cmd_pqc_scan)

    p = sub.add_parser("update-baseline", help="write baselines/metrics.json and append history")
    p.set_defaults(func=cmd_update_baseline)

    p = sub.add_parser("init", help="add qops.yaml, an example circuit and CI workflows to this repo")
    p.add_argument("--no-example", action="store_true", help="skip the example circuit")
    p.set_defaults(func=cmd_init)

    args = parser.parse_args(argv)
    return args.func(args)
