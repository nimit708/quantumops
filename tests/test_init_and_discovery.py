from qops.circuits import discover
from qops.cli import main
from qops.config import load_config


def test_init_creates_files_once(tmp_path, capsys):
    assert main(["--root", str(tmp_path), "init"]) == 0
    for rel in ["qops.yaml", "circuits/example_bell.py",
                ".github/workflows/quantumops-ci.yml", ".github/workflows/quantumops-baseline.yml"]:
        assert (tmp_path / rel).is_file(), rel
    ci = (tmp_path / ".github/workflows/quantumops-ci.yml").read_text()
    assert "{{QOPS" not in ci and "git+https://github.com/nimit708/quantumops@v" in ci
    (tmp_path / "qops.yaml").write_text("# mine\n")
    main(["--root", str(tmp_path), "init"])
    assert (tmp_path / "qops.yaml").read_text() == "# mine\n"  # never overwritten
    assert ".qops/" in (tmp_path / ".gitignore").read_text()


def test_auto_discovery_without_circuits_dir(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "a.py").write_text("from qiskit import QuantumCircuit\ndef build():\n    return QuantumCircuit(1)\n")
    (tmp_path / "pkg" / "helper.py").write_text("import qiskit\n")
    (tmp_path / "test_x.py").write_text("from qiskit import QuantumCircuit\ndef build(): raise RuntimeError\n")
    cfg = load_config(tmp_path)
    specs = discover(tmp_path, cfg["circuits_dir"], cfg["pqc"]["exclude"])
    assert [s.name for s in specs] == ["a"]
    assert specs[0].expected is None


def test_user_excludes_add_to_defaults(tmp_path):
    (tmp_path / "qops.yaml").write_text("pqc:\n  exclude: [vendor]\n")
    excludes = load_config(tmp_path)["pqc"]["exclude"]
    assert "vendor" in excludes and ".git" in excludes and ".terraform" in excludes
