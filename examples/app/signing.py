"""DEMO ONLY: classical signing code that the PQC lint should flag."""
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

JWT_ALGORITHM = "RS256"


def sign_release(artifact: bytes) -> bytes:
    key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    return key.sign(
        artifact,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
        hashes.SHA256(),
    )
