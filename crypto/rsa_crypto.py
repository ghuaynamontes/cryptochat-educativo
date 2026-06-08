from __future__ import annotations

import base64
import binascii
import uuid
from dataclasses import asdict, dataclass

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa


RSA_MIN_BITS = 2048
RSA_PUBLIC_EXPONENT = 65537
ALGORITHM_NAME = "RSA-OAEP"
PADDING_NAME = "OAEP-SHA256"

_KEY_STORE: dict[str, dict[str, str | int]] = {}


@dataclass(frozen=True)
class RsaKeyLesson:
    key_id: str
    algorithm: str
    bits: int
    public_exponent: int
    public_key_pem: str
    private_key_pem: str
    steps: list[str]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class RsaEncryptLesson:
    algorithm: str
    plaintext: str
    ciphertext: str
    ciphertext_bytes: int
    public_key_fingerprint: str
    flow: list[dict[str, str]]
    technical: list[dict[str, str]]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class RsaDecryptLesson:
    algorithm: str
    ciphertext: str
    plaintext: str
    private_key_fingerprint: str
    flow: list[dict[str, str]]
    technical: list[dict[str, str]]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _b64(value: bytes) -> str:
    return base64.b64encode(value).decode("ascii")


def _from_b64(value: str, field_name: str) -> bytes:
    if not value:
        raise ValueError(f"{field_name} no puede estar vacio.")

    try:
        return base64.b64decode(value.encode("ascii"), validate=True)
    except (binascii.Error, UnicodeEncodeError) as exc:
        raise ValueError(f"{field_name} debe estar codificado en Base64 valido.") from exc


def _short_pem_fingerprint(pem: str) -> str:
    digest = hashes.Hash(hashes.SHA256())
    digest.update(pem.encode("ascii"))
    fingerprint = digest.finalize().hex()
    return f"{fingerprint[:16]}...{fingerprint[-16:]}"


def _serialize_private_key(private_key) -> str:
    return private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("ascii")


def _serialize_public_key(public_key) -> str:
    return public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("ascii")


def _load_private_key(private_key_pem: str):
    if not private_key_pem:
        raise ValueError("La clave privada es obligatoria.")
    return serialization.load_pem_private_key(private_key_pem.encode("ascii"), password=None)


def _load_public_key(public_key_pem: str):
    if not public_key_pem:
        raise ValueError("La clave publica es obligatoria.")
    return serialization.load_pem_public_key(public_key_pem.encode("ascii"))


def _store_keys(private_key_pem: str, public_key_pem: str, bits: int) -> str:
    key_id = uuid.uuid4().hex
    _KEY_STORE[key_id] = {
        "bits": bits,
        "public_exponent": RSA_PUBLIC_EXPONENT,
        "private_key_pem": private_key_pem,
        "public_key_pem": public_key_pem,
    }
    return key_id


def get_keypair(key_id: str) -> dict[str, str | int]:
    if not key_id or key_id not in _KEY_STORE:
        raise ValueError("No se encontro el par de llaves en memoria.")
    return _KEY_STORE[key_id]


def generate_private_key(bits: int = RSA_MIN_BITS) -> str:
    if bits < RSA_MIN_BITS:
        raise ValueError("RSA educativo usa minimo 2048 bits.")

    private_key = rsa.generate_private_key(
        public_exponent=RSA_PUBLIC_EXPONENT,
        key_size=bits,
    )
    return _serialize_private_key(private_key)


def generate_public_key(private_key_pem: str) -> str:
    private_key = _load_private_key(private_key_pem)
    return _serialize_public_key(private_key.public_key())


def generate_rsa_keypair(bits: int = RSA_MIN_BITS) -> dict[str, object]:
    private_key_pem = generate_private_key(bits)
    public_key_pem = generate_public_key(private_key_pem)
    key_id = _store_keys(private_key_pem, public_key_pem, bits)

    return RsaKeyLesson(
        key_id=key_id,
        algorithm=ALGORITHM_NAME,
        bits=bits,
        public_exponent=RSA_PUBLIC_EXPONENT,
        public_key_pem=public_key_pem,
        private_key_pem=private_key_pem,
        steps=[
            "Generar clave privada RSA en memoria.",
            "Derivar clave publica desde la clave privada.",
            "Exportar Public Key PEM.",
            "Exportar Private Key PEM.",
            "Guardar el par con key_id temporal en memoria.",
        ],
    ).to_dict()


def encrypt_rsa(plaintext: str, public_key_pem: str) -> dict[str, object]:
    if not isinstance(plaintext, str) or not plaintext:
        raise ValueError("El mensaje no puede estar vacio.")

    public_key = _load_public_key(public_key_pem)
    ciphertext = public_key.encrypt(
        plaintext.encode("utf-8"),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    ciphertext_base64 = _b64(ciphertext)
    fingerprint = _short_pem_fingerprint(public_key_pem)

    return RsaEncryptLesson(
        algorithm=ALGORITHM_NAME,
        plaintext=plaintext,
        ciphertext=ciphertext_base64,
        ciphertext_bytes=len(ciphertext),
        public_key_fingerprint=fingerprint,
        flow=[
            {"label": "Mensaje", "value": plaintext},
            {"label": "Clave Publica", "value": f"PEM SHA-256 {fingerprint}"},
            {"label": "RSA Encrypt", "value": f"{ALGORITHM_NAME} con {PADDING_NAME}"},
            {"label": "Ciphertext", "value": ciphertext_base64},
        ],
        technical=[
            {"label": "Algoritmo", "value": ALGORITHM_NAME},
            {"label": "Padding", "value": PADDING_NAME},
            {"label": "Ciphertext bytes", "value": str(len(ciphertext))},
            {"label": "Public Key Fingerprint", "value": fingerprint},
        ],
    ).to_dict()


def decrypt_rsa(ciphertext: str, private_key_pem: str) -> dict[str, object]:
    private_key = _load_private_key(private_key_pem)
    ciphertext_bytes = _from_b64(ciphertext, "Ciphertext")
    plaintext_bytes = private_key.decrypt(
        ciphertext_bytes,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    plaintext = plaintext_bytes.decode("utf-8")
    fingerprint = _short_pem_fingerprint(private_key_pem)

    return RsaDecryptLesson(
        algorithm=ALGORITHM_NAME,
        ciphertext=ciphertext,
        plaintext=plaintext,
        private_key_fingerprint=fingerprint,
        flow=[
            {"label": "Clave Privada", "value": f"PEM SHA-256 {fingerprint}"},
            {"label": "RSA Decrypt", "value": f"{ALGORITHM_NAME} revierte el cifrado."},
            {"label": "Mensaje Original", "value": plaintext},
        ],
        technical=[
            {"label": "Algoritmo", "value": ALGORITHM_NAME},
            {"label": "Padding", "value": PADDING_NAME},
            {"label": "Private Key Fingerprint", "value": fingerprint},
        ],
    ).to_dict()


def build_round_trip_flow(
    plaintext: str,
    public_key_pem: str,
    ciphertext: str,
    private_key_pem: str,
    original_message: str,
) -> list[dict[str, str]]:
    return [
        {"label": "Mensaje", "value": plaintext},
        {"label": "Clave Publica", "value": f"PEM SHA-256 {_short_pem_fingerprint(public_key_pem)}"},
        {"label": "RSA Encrypt", "value": f"{ALGORITHM_NAME} con {PADDING_NAME}"},
        {"label": "Ciphertext", "value": ciphertext},
        {"label": "Clave Privada", "value": f"PEM SHA-256 {_short_pem_fingerprint(private_key_pem)}"},
        {"label": "RSA Decrypt", "value": f"{ALGORITHM_NAME} revierte el cifrado."},
        {"label": "Mensaje Original", "value": original_message},
    ]


def encrypt_rsa_oaep(plaintext: str, public_key_pem: str) -> dict[str, object]:
    return encrypt_rsa(plaintext, public_key_pem)


def decrypt_rsa_oaep(ciphertext: str, private_key_pem: str) -> str:
    return decrypt_rsa(ciphertext, private_key_pem)["plaintext"]  # type: ignore[return-value]
