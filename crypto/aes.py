from __future__ import annotations

import base64
import binascii
import os
from dataclasses import asdict, dataclass

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


AES_KEY_SIZE_BYTES = 32
AES_KEY_SIZE_BITS = AES_KEY_SIZE_BYTES * 8
AES_BLOCK_SIZE_BITS = algorithms.AES.block_size
AES_BLOCK_SIZE_BYTES = AES_BLOCK_SIZE_BITS // 8
ALGORITHM_NAME = "AES-256-CBC"
PADDING_NAME = "PKCS7"


@dataclass(frozen=True)
class AesLesson:
    algorithm: str
    mode: str
    key_size_bits: int
    block_size_bits: int
    plaintext: str
    key_base64: str
    key_hex: str
    iv: str
    iv_hex: str
    padded_plaintext_hex: str
    padding_added_bytes: int
    ciphertext: str
    ciphertext_hex: str
    base64_result: str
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


def _validate_key(key: bytes) -> None:
    if len(key) != AES_KEY_SIZE_BYTES:
        raise ValueError("La key AES-256 debe medir exactamente 32 bytes.")


def _validate_iv(iv: bytes) -> None:
    if len(iv) != AES_BLOCK_SIZE_BYTES:
        raise ValueError("El IV para AES-CBC debe medir exactamente 16 bytes.")


def _pad(plaintext: bytes) -> tuple[bytes, int]:
    padder = padding.PKCS7(AES_BLOCK_SIZE_BITS).padder()
    padded = padder.update(plaintext) + padder.finalize()
    return padded, len(padded) - len(plaintext)


def _unpad(padded_plaintext: bytes) -> bytes:
    unpadder = padding.PKCS7(AES_BLOCK_SIZE_BITS).unpadder()
    return unpadder.update(padded_plaintext) + unpadder.finalize()


def _build_technical(iv: bytes, ciphertext: bytes) -> list[dict[str, str]]:
    base64_result = _b64(ciphertext)
    return [
        {"label": "Algoritmo", "value": ALGORITHM_NAME},
        {"label": "Tamano de llave", "value": f"{AES_KEY_SIZE_BITS} bits"},
        {"label": "IV", "value": _b64(iv)},
        {"label": "Ciphertext", "value": ciphertext.hex()},
        {"label": "Base64 Resultante", "value": base64_result},
    ]


def encrypt_aes(plaintext: str) -> dict[str, object]:
    if not isinstance(plaintext, str) or not plaintext:
        raise ValueError("El texto plano no puede estar vacio.")

    key = os.urandom(AES_KEY_SIZE_BYTES)
    iv = os.urandom(AES_BLOCK_SIZE_BYTES)
    plaintext_bytes = plaintext.encode("utf-8")
    padded_plaintext, padding_added = _pad(plaintext_bytes)

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded_plaintext) + encryptor.finalize()
    base64_result = _b64(ciphertext)

    lesson = AesLesson(
        algorithm=ALGORITHM_NAME,
        mode="CBC",
        key_size_bits=AES_KEY_SIZE_BITS,
        block_size_bits=AES_BLOCK_SIZE_BITS,
        plaintext=plaintext,
        key_base64=_b64(key),
        key_hex=key.hex(),
        iv=_b64(iv),
        iv_hex=iv.hex(),
        padded_plaintext_hex=padded_plaintext.hex(),
        padding_added_bytes=padding_added,
        ciphertext=base64_result,
        ciphertext_hex=ciphertext.hex(),
        base64_result=base64_result,
        flow=[
            {"label": "Texto Plano", "value": plaintext},
            {
                "label": "Padding",
                "value": f"{PADDING_NAME} agrega {padding_added} byte(s): {padded_plaintext.hex()}",
            },
            {"label": "AES Encrypt", "value": f"{ALGORITHM_NAME} cifra bloques de 128 bits."},
            {"label": "Ciphertext", "value": ciphertext.hex()},
            {"label": "Base64", "value": base64_result},
        ],
        technical=_build_technical(iv, ciphertext),
    )
    return lesson.to_dict()


def decrypt_aes(base64_result: str, key_base64: str, iv_base64: str) -> dict[str, object]:
    ciphertext = _from_b64(base64_result, "Base64 Resultante")
    key = _from_b64(key_base64, "Key")
    iv = _from_b64(iv_base64, "IV")
    _validate_key(key)
    _validate_iv(iv)

    if len(ciphertext) % AES_BLOCK_SIZE_BYTES != 0:
        raise ValueError("El ciphertext AES-CBC debe tener longitud multiplo de 16 bytes.")

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()
    plaintext_bytes = _unpad(padded_plaintext)
    plaintext = plaintext_bytes.decode("utf-8")

    return {
        "algorithm": ALGORITHM_NAME,
        "mode": "decrypt",
        "plaintext": plaintext,
        "padded_plaintext_hex": padded_plaintext.hex(),
        "padding_removed_bytes": len(padded_plaintext) - len(plaintext_bytes),
        "flow": [
            {"label": "Base64", "value": base64_result},
            {"label": "Ciphertext", "value": ciphertext.hex()},
            {"label": "AES Decrypt", "value": f"{ALGORITHM_NAME} usa la misma key y el IV."},
            {
                "label": "Unpadding",
                "value": f"{PADDING_NAME} retira {len(padded_plaintext) - len(plaintext_bytes)} byte(s).",
            },
            {"label": "Texto Plano", "value": plaintext},
        ],
        "technical": _build_technical(iv, ciphertext),
    }


def encrypt_aes_256(plaintext: str) -> dict[str, object]:
    return encrypt_aes(plaintext)


def decrypt_aes_256(base64_result: str, key_base64: str, iv_base64: str) -> dict[str, object]:
    return decrypt_aes(base64_result, key_base64, iv_base64)
