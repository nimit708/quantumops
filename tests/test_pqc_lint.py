from pathlib import Path

from qops.pqc_lint import load_rules, scan

ROOT = Path(__file__).resolve().parents[1]
RULES = load_rules(ROOT / "rules" / "pqc")


def _scan(tmp_path: Path, name: str, body: str) -> list[dict]:
    (tmp_path / name).write_text(body)
    return scan(tmp_path, RULES, [])


def test_kms_rsa_signing_key_is_high(tmp_path):
    tf = 'resource "aws_kms_key" "k" {\n  customer_master_key_spec = "RSA_2048"\n  key_usage = "SIGN_VERIFY"\n}\n'
    findings = _scan(tmp_path, "main.tf", tf)
    assert [f["rule"] for f in findings] == ["AWS-KMS-CLASSICAL-SIGNING"]
    assert findings[0]["line"] == 2


def test_ml_dsa_and_symmetric_keys_are_clean(tmp_path):
    tf = (
        'resource "aws_kms_key" "pq" {\n  customer_master_key_spec = "ML_DSA_65"\n  key_usage = "SIGN_VERIFY"\n}\n'
        'resource "aws_kms_key" "sym" {\n  description = "aes"\n}\n'
    )
    assert _scan(tmp_path, "main.tf", tf) == []


def test_alb_policies(tmp_path):
    tf = (
        'resource "aws_lb_listener" "old" {\n  ssl_policy = "ELBSecurityPolicy-2016-08"\n}\n'
        'resource "aws_lb_listener" "tls12" {\n  ssl_policy = "ELBSecurityPolicy-TLS-1-2-2017-01"\n}\n'
        'resource "aws_lb_listener" "tls13" {\n  ssl_policy = "ELBSecurityPolicy-TLS13-1-2-2021-06"\n}\n'
    )
    rules = sorted(f["rule"] for f in _scan(tmp_path, "lb.tf", tf))
    assert rules == ["AWS-ALB-NO-TLS13", "AWS-ALB-OLD-TLS-POLICY"]


def test_cloudfront_modern_tls_is_clean(tmp_path):
    tf = 'resource "aws_cloudfront_distribution" "d" {\n  viewer_certificate {\n    minimum_protocol_version = "TLSv1.2_2021"\n  }\n}\n'
    assert _scan(tmp_path, "cdn.tf", tf) == []


def test_python_rsa_signing(tmp_path):
    py = "key = rsa.generate_private_key(public_exponent=65537, key_size=2048)\nsig = key.sign(d, padding.PSS(mgf=m, salt_length=1), h)\n"
    rules = {f["rule"] for f in _scan(tmp_path, "app.py", py)}
    assert rules == {"PY-RSA-KEYGEN", "PY-RSA-SIGN"}


def test_tls_versions_in_config(tmp_path):
    findings = _scan(tmp_path, "nginx.conf", "ssl_protocols TLSv1.2 TLSv1.3;\n")
    assert findings == []
    findings = _scan(tmp_path, "old.conf", "ssl_protocols TLSv1 TLSv1.1 TLSv1.2;\n")
    assert [f["rule"] for f in findings] == ["TLS-OLD-PROTOCOL"]
