"""Pattern-based post-quantum readiness lint for application code and AWS Terraform.

Two kinds of rule, both loaded from rules/pqc/*.yaml:
  - line rules: a regex matched line by line in files whose names match `files`
  - terraform rules: matched against one `resource "TYPE" "NAME" { ... }` block,
    using attribute regexes in `when` (all must match) and `unless` (none may match)
"""
from __future__ import annotations

import fnmatch
import os
import re
from pathlib import Path

import yaml

SEVERITY_ORDER = {"high": 0, "medium": 1, "info": 2}
RESOURCE_RE = re.compile(r'^\s*resource\s+"([^"]+)"\s+"([^"]+)"\s*\{', re.MULTILINE)


def load_rules(rules_dirs) -> list[dict]:
    if isinstance(rules_dirs, Path):
        rules_dirs = [rules_dirs]
    rules = []
    for path in sorted(p for d in rules_dirs for p in d.glob("*.yaml")):
        for rule in yaml.safe_load(path.read_text()) or []:
            rule.setdefault("kind", "line")
            rules.append(rule)
    return rules


def _iter_files(root: Path, exclude: list[str]):
    excluded = set(exclude)
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root)
        dirnames[:] = [d for d in dirnames if d not in excluded and str(rel_dir / d) not in excluded]
        for filename in filenames:
            yield Path(dirpath) / filename


def _terraform_blocks(text: str):
    """Yields (type, name, start_line, block_text) for each resource block."""
    for match in RESOURCE_RE.finditer(text):
        depth, i = 0, match.end() - 1
        while i < len(text):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        start_line = text.count("\n", 0, match.start()) + 1
        yield match.group(1), match.group(2), start_line, text[match.start(): i + 1]


def _attr(block: str, name: str) -> tuple[str | None, int]:
    m = re.search(rf'^\s*{re.escape(name)}\s*=\s*"([^"]*)"', block, re.MULTILINE)
    if not m:
        return None, 0
    return m.group(1), block.count("\n", 0, m.start())


def _check_terraform(rule: dict, rel: str, text: str) -> list[dict]:
    findings = []
    for rtype, rname, start_line, block in _terraform_blocks(text):
        if rtype != rule["resource"]:
            continue
        matched, line_offset, evidence = True, 0, []
        for attr, pattern in (rule.get("when") or {}).items():
            value, offset = _attr(block, attr)
            if value is None or not re.search(pattern, value):
                matched = False
                break
            line_offset = line_offset or offset
            evidence.append(f'{attr} = "{value}"')
        if not matched:
            continue
        if any(
            (value := _attr(block, attr)[0]) is not None and re.search(pattern, value)
            for attr, pattern in (rule.get("unless") or {}).items()
        ):
            continue
        findings.append(
            {
                "rule": rule["id"],
                "severity": rule["severity"],
                "title": rule["title"],
                "fix": rule.get("fix", ""),
                "file": rel,
                "line": start_line + line_offset,
                "evidence": f'{rtype}.{rname}: ' + (", ".join(evidence) or "resource present"),
            }
        )
    return findings


def scan(root: Path, rules: list[dict], exclude: list[str]) -> list[dict]:
    findings = []
    for path in _iter_files(root, exclude):
        rel = str(path.relative_to(root))
        file_rules = [r for r in rules if any(fnmatch.fnmatch(path.name, g) for g in r.get("files", ["*"]))]
        if not file_rules:
            continue
        try:
            text = path.read_text(errors="ignore")
        except OSError:
            continue
        lines = text.splitlines()
        for rule in file_rules:
            if rule["kind"] == "terraform":
                findings.extend(_check_terraform(rule, rel, text))
                continue
            pattern = re.compile(rule["pattern"])
            for number, line in enumerate(lines, start=1):
                if pattern.search(line):
                    findings.append(
                        {
                            "rule": rule["id"],
                            "severity": rule["severity"],
                            "title": rule["title"],
                            "fix": rule.get("fix", ""),
                            "file": rel,
                            "line": number,
                            "evidence": line.strip()[:160],
                        }
                    )
    findings.sort(key=lambda f: (SEVERITY_ORDER.get(f["severity"], 9), f["file"], f["line"]))
    return findings


def summarise(findings: list[dict]) -> dict:
    counts = {"high": 0, "medium": 0, "info": 0}
    for f in findings:
        counts[f["severity"]] = counts.get(f["severity"], 0) + 1
    return counts
