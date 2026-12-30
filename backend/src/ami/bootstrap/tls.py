from base64 import b64encode
from datetime import timedelta
from hashlib import sha256
from ipaddress import ip_address

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec

from ami.shared import utcnow

from .cluster import HOST
from .secrets_store import create


def issue(home):
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "AMI local fixture")])
    now = utcnow()
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .serial_number(x509.random_serial_number())
        .public_key(key.public_key())
        .not_valid_before(now - timedelta(minutes=1))
        .not_valid_after(now + timedelta(days=180))
        .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ip_address(HOST))]), False)
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), True)
        .add_extension(x509.ExtendedKeyUsage([x509.ExtendedKeyUsageOID.SERVER_AUTH]), False)
        .sign(key, hashes.SHA256())
    )
    (home / "server.key").write_bytes(
        key.private_bytes(
            ser.Encoding.PEM,
            ser.PrivateFormat.PKCS8,
            ser.BestAvailableEncryption(create(home, "tls").encode("ascii")),
        )
    )
    (home / "server.pem").write_bytes(cert.public_bytes(ser.Encoding.PEM))


def pin(home):
    cert = x509.load_pem_x509_certificate((home / "server.pem").read_bytes())
    if not cert.not_valid_before_utc <= utcnow() < cert.not_valid_after_utc:
        raise RuntimeError("Local certificate expired. Renew it first.")
    key = cert.public_key().public_bytes(ser.Encoding.DER, ser.PublicFormat.SubjectPublicKeyInfo)
    return b64encode(sha256(key).digest()).decode()
