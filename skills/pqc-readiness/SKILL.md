---
name: pqc-readiness
description: Classify and prioritise post-quantum cryptography findings from the QuantumOps PQC lint, for application code and AWS Terraform. Use when explaining PQC scan results or planning a migration.
---

# PQC readiness

## Background to apply
- Large quantum computers would break public-key crypto (RSA, ECC/ECDSA/ECDH, DH). Symmetric crypto (AES-256) and modern hashes (SHA-256+) are largely fine.
- Two problems: **confidentiality** (harvest now, decrypt later), fixed by ML-KEM key exchange, usually as hybrid X25519MLKEM768 in TLS 1.3; and **long-lived signatures** (code, firmware, documents), fixed by ML-DSA.
- UK NCSC milestones: discovery and plan by 2028, priority migration by 2031, complete by 2035.

## Priority
- **high**: long-lived signing keys (code or artifact signing with RSA/ECDSA), RSA/ECC used to encrypt data at rest, TLS policies that still allow TLS 1.0/1.1.
- **medium**: RSA/ECC key generation in app code, SSH RSA keys, TLS configs without TLS 1.3.
- **info**: public ACM certificates on RSA/ECDSA (track; public PQC certificates are not mainstream yet), uses that providers will migrate for you.

## AWS specifics
- KMS: `customer_master_key_spec` RSA_* or ECC_* → suggest `ML_DSA_44/65/87` for signing, or `ML_KEM_*` for key establishment where the use case fits.
- ALB/NLB `ssl_policy`: old policies such as `ELBSecurityPolicy-2016-08` allow TLS 1.0. Suggest a TLS 1.3 policy, and check AWS's current policy list for post-quantum hybrid options rather than naming one from memory.
- CloudFront `minimum_protocol_version` below `TLSv1.2_2021` → raise it.

## Rules
- Findings are pattern matches. Say "likely" and ask a human to confirm.
- Do not name a product, policy or version as PQC-ready unless it is in the report or the user confirmed it.
