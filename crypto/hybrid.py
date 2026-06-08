from __future__ import annotations

import base64
import os
from dataclasses import asdict, dataclass

from cryptography.hazmat.primitives import hashes, padding, serialization
from cryptography.hazmat.primitives.asymmetric import padding as asymmetric_padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from crypto.aes import AES_BLOCK_SIZE_BYTES, AES_BLOCK_SIZE_BITS, AES_KEY_SIZE_BYTES
from crypto.rsa_crypto import generate_private_key, generate_public_key


HYBRID_ALGORITHM = "AES-256-CBC + RSA-OAEP"
AES_LABEL = "AES-256-CBC"
RSA_LABEL = "RSA-OAEP-SHA256"


@dataclass(frozen=True)
class HybridLesson:
    algorithm: str
    plaintext: str
    aes_key_base64: str
    aes_key_hex: str
    iv: str
    ciphertext: str
    ciphertext_hex: str
    encrypted_key: str
    encrypted_key_hex: str
    decrypted_key_base64: str
    original_message: str
    public_key_pem: str
    private_key_pem: str
    message_flow: list[dict[str, str]]
    key_flow: list[dict[str, str]]
    receive_flow: list[dict[str, str]]
    transmission: list[dict[str, str]]
    explanations: list[dict[str, str]]
    technical: list[dict[str, str]]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _b64(value: bytes) -> str:
    return base64.b64encode(value).decode("ascii")


def _pad(plaintext: bytes) -> tuple[bytes, int]:
    padder = padding.PKCS7(AES_BLOCK_SIZE_BITS).padder()
    padded = padder.update(plaintext) + padder.finalize()
    return padded, len(padded) - len(plaintext)


def _unpad(padded_plaintext: bytes) -> bytes:
    unpadder = padding.PKCS7(AES_BLOCK_SIZE_BITS).unpadder()
    return unpadder.update(padded_plaintext) + unpadder.finalize()


def _aes_encrypt(plaintext: str, aes_key: bytes, iv: bytes) -> tuple[bytes, bytes, int]:
    plaintext_bytes = plaintext.encode("utf-8")
    padded_plaintext, padding_added = _pad(plaintext_bytes)
    cipher = Cipher(algorithms.AES(aes_key), modes.CBC(iv))
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded_plaintext) + encryptor.finalize()
    return ciphertext, padded_plaintext, padding_added


def _aes_decrypt(ciphertext: bytes, aes_key: bytes, iv: bytes) -> str:
    cipher = Cipher(algorithms.AES(aes_key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()
    return _unpad(padded_plaintext).decode("utf-8")


def _rsa_encrypt_key(aes_key: bytes, public_key_pem: str) -> bytes:
    public_key = serialization.load_pem_public_key(public_key_pem.encode("ascii"))
    return public_key.encrypt(
        aes_key,
        asymmetric_padding.OAEP(
            mgf=asymmetric_padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )


def _rsa_decrypt_key(encrypted_key: bytes, private_key_pem: str) -> bytes:
    private_key = serialization.load_pem_private_key(private_key_pem.encode("ascii"), password=None)
    return private_key.decrypt(
        encrypted_key,
        asymmetric_padding.OAEP(
            mgf=asymmetric_padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )


def simulate_hybrid_crypto(message: str) -> dict[str, object]:
    if not isinstance(message, str) or not message:
        raise ValueError("El mensaje no puede estar vacio.")

    private_key_pem = generate_private_key()
    public_key_pem = generate_public_key(private_key_pem)
    aes_key = os.urandom(AES_KEY_SIZE_BYTES)
    iv = os.urandom(AES_BLOCK_SIZE_BYTES)

    ciphertext, padded_plaintext, padding_added = _aes_encrypt(message, aes_key, iv)
    encrypted_key = _rsa_encrypt_key(aes_key, public_key_pem)

    decrypted_key = _rsa_decrypt_key(encrypted_key, private_key_pem)
    original_message = _aes_decrypt(ciphertext, decrypted_key, iv)

    if decrypted_key != aes_key:
        raise ValueError("La llave AES recuperada no coincide con la llave original.")

    ciphertext_base64 = _b64(ciphertext)
    encrypted_key_base64 = _b64(encrypted_key)
    aes_key_base64 = _b64(aes_key)
    decrypted_key_base64 = _b64(decrypted_key)
    iv_base64 = _b64(iv)

    lesson = HybridLesson(
        algorithm=HYBRID_ALGORITHM,
        plaintext=message,
        aes_key_base64=aes_key_base64,
        aes_key_hex=aes_key.hex(),
        iv=iv_base64,
        ciphertext=ciphertext_base64,
        ciphertext_hex=ciphertext.hex(),
        encrypted_key=encrypted_key_base64,
        encrypted_key_hex=encrypted_key.hex(),
        decrypted_key_base64=decrypted_key_base64,
        original_message=original_message,
        public_key_pem=public_key_pem,
        private_key_pem=private_key_pem,
        message_flow=[
            {"label": "Mensaje", "value": message},
            {"label": "AES Encrypt", "value": f"{AES_LABEL} con padding PKCS7 ({padding_added} byte(s))."},
            {"label": "Ciphertext", "value": ciphertext_base64},
        ],
        key_flow=[
            {"label": "AES Key", "value": aes_key_base64},
            {"label": "RSA Encrypt", "value": f"{RSA_LABEL} cifra la key AES para transportarla."},
            {"label": "Encrypted Key", "value": encrypted_key_base64},
        ],
        receive_flow=[
            {"label": "Transmision", "value": "Ciphertext + Encrypted Key + IV"},
            {"label": "RSA Decrypt Key", "value": decrypted_key_base64},
            {"label": "AES Decrypt Message", "value": f"{AES_LABEL} usa la key recuperada y el IV."},
            {"label": "Mensaje Original", "value": original_message},
        ],
        transmission=[
            {"label": "Ciphertext", "value": ciphertext_base64},
            {"label": "Encrypted Key", "value": encrypted_key_base64},
            {"label": "IV", "value": iv_base64},
        ],
        explanations=[
            {
                "label": "1. Generar llave AES",
                "value": "Se crea una key simetrica aleatoria de 256 bits para cifrar solo este mensaje.",
            },
            {
                "label": "2. Cifrar mensaje con AES",
                "value": "AES-CBC cifra el mensaje ya acolchado; el IV permite que mensajes iguales no produzcan el mismo ciphertext.",
            },
            {
                "label": "3. Cifrar llave AES usando RSA",
                "value": "La Public Key RSA cifra la key AES para que solo la Private Key correspondiente pueda recuperarla.",
            },
            {
                "label": "4. Enviar ambos elementos",
                "value": "Se transmite el ciphertext del mensaje junto con la key AES cifrada y el IV.",
            },
            {
                "label": "5. Descifrar llave AES",
                "value": "El receptor usa su Private Key RSA para recuperar la key AES original.",
            },
            {
                "label": "6. Descifrar mensaje",
                "value": "Con la key AES recuperada y el IV, AES-CBC descifra el mensaje original.",
            },
        ],
        technical=[
            {"label": "Algoritmo Hibrido", "value": HYBRID_ALGORITHM},
            {"label": "AES Key Size", "value": f"{AES_KEY_SIZE_BYTES * 8} bits"},
            {"label": "AES Block Size", "value": f"{AES_BLOCK_SIZE_BITS} bits"},
            {"label": "IV", "value": iv_base64},
            {"label": "Padding", "value": f"PKCS7 agrega {padding_added} byte(s): {padded_plaintext.hex()}"},
            {"label": "Encrypted Key bytes", "value": str(len(encrypted_key))},
        ],
    )
    return lesson.to_dict()
