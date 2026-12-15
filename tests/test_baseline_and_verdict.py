from qops.baseline import compare
from qops.report import verdict

METRICS = ["depth", "two_qubit_gates"]


def test_levels():
    base = {"a": {"depth": 10, "two_qubit_gates": 4}, "gone": {"depth": 1, "two_qubit_gates": 0}}
    cur = {
        "a": {"depth": 12, "two_qubit_gates": 4},  # +20% depth -> warn
        "new": {"depth": 3, "two_qubit_gates": 1},
    }
    rows = {r["circuit"]: r["level"] for r in compare(cur, base, METRICS, 10, 25)}
    assert rows == {"a": "warn", "new": "new", "gone": "removed"}


def test_fail_and_improved():
    base = {"a": {"depth": 10, "two_qubit_gates": 4}, "b": {"depth": 10, "two_qubit_gates": 4}}
    cur = {"a": {"depth": 10, "two_qubit_gates": 6}, "b": {"depth": 8, "two_qubit_gates": 4}}
    rows = {r["circuit"]: r["level"] for r in compare(cur, base, METRICS, 10, 25)}
    assert rows == {"a": "fail", "b": "improved"}


def test_verdict_accept_label_downgrades_metric_fail_only():
    diff = [{"circuit": "a", "level": "fail"}]
    clean = {"high": 0, "medium": 0, "info": 0}
    assert verdict([], diff, clean, "none", accepted=False)[0] == "fail"
    assert verdict([], diff, clean, "none", accepted=True)[0] == "warn"
    failed_test = [{"circuit": "b", "passed": False}]
    assert verdict(failed_test, diff, clean, "none", accepted=True)[0] == "fail"


def test_pqc_only_warns_by_default():
    counts = {"high": 2, "medium": 0, "info": 0}
    assert verdict([], [], counts, "none", False)[0] == "warn"
    assert verdict([], [], counts, "high", False)[0] == "fail"
