from __future__ import annotations

from crypto.aes import decrypt_aes, encrypt_aes
from crypto.hybrid import simulate_hybrid_crypto
from crypto.rsa_crypto import (
    build_round_trip_flow,
    decrypt_rsa,
    encrypt_rsa,
    generate_rsa_keypair,
    get_keypair,
)
from crypto.vigenere import VigenereValidationError, explain_vigenere


class CryptoService:
    @staticmethod
    def algorithms() -> list[dict[str, str]]:
        return [
            {
                "id": "vigenere",
                "name": "Vigenere Cipher",
                "category": "Clasica",
                "status": "laboratorio",
            },
            {
                "id": "aes-256-cbc",
                "name": "AES-256-CBC",
                "category": "Moderna simetrica",
                "status": "laboratorio",
            },
            {
                "id": "rsa-oaep",
                "name": "RSA OAEP",
                "category": "Clave publica",
                "status": "laboratorio",
            },
            {
                "id": "hybrid",
                "name": "Criptografia Hibrida",
                "category": "AES + RSA",
                "status": "laboratorio",
            },
        ]

    @staticmethod
    def vigenere_lesson(text: str, key: str, mode: str = "encrypt") -> dict[str, object]:
        if mode not in ("encrypt", "decrypt"):
            raise VigenereValidationError("Modo no soportado.")

        lesson = explain_vigenere(text, key, mode)  # type: ignore[arg-type]
        return {
            "algorithm": "vigenere",
            "mode": mode,
            "plaintext": lesson["input"] if mode == "encrypt" else lesson["result"],
            "ciphertext": lesson["result"] if mode == "encrypt" else lesson["input"],
            "lesson": lesson,
        }

    @staticmethod
    def aes_encrypt_lesson(plaintext: str) -> dict[str, object]:
        lesson = encrypt_aes(plaintext)
        return {
            "algorithm": "aes-256-cbc",
            "plaintext": lesson["plaintext"],
            "ciphertext": lesson["base64_result"],
            "lesson": lesson,
        }

    @staticmethod
    def aes_decrypt(base64_result: str, key_base64: str, iv_base64: str) -> dict[str, object]:
        return decrypt_aes(base64_result, key_base64, iv_base64)

    @staticmethod
    def rsa_keypair(bits: int = 2048) -> dict[str, object]:
        lesson = generate_rsa_keypair(bits)
        return {"algorithm": "rsa-oaep", "key_id": lesson["key_id"], "lesson": lesson}

    @staticmethod
    def rsa_encrypt_lesson(
        plaintext: str,
        public_key: str = "",
        key_id: str = "",
    ) -> dict[str, object]:
        if key_id and not public_key:
            public_key = str(get_keypair(key_id)["public_key_pem"])

        lesson = encrypt_rsa(plaintext, public_key)
        return {
            "algorithm": "rsa-oaep",
            "plaintext": plaintext,
            "ciphertext": lesson["ciphertext"],
            "lesson": lesson,
        }

    @staticmethod
    def rsa_decrypt(
        ciphertext: str,
        private_key: str = "",
        key_id: str = "",
    ) -> dict[str, object]:
        if key_id and not private_key:
            private_key = str(get_keypair(key_id)["private_key_pem"])

        return decrypt_rsa(ciphertext, private_key)

    @staticmethod
    def rsa_round_trip_lesson(
        plaintext: str,
        key_id: str = "",
        public_key: str = "",
        private_key: str = "",
    ) -> dict[str, object]:
        if key_id:
            keypair = get_keypair(key_id)
            public_key = public_key or str(keypair["public_key_pem"])
            private_key = private_key or str(keypair["private_key_pem"])

        encrypted = encrypt_rsa(plaintext, public_key)
        decrypted = decrypt_rsa(str(encrypted["ciphertext"]), private_key)
        flow = build_round_trip_flow(
            plaintext,
            public_key,
            str(encrypted["ciphertext"]),
            private_key,
            str(decrypted["plaintext"]),
        )

        return {
            "algorithm": "rsa-oaep",
            "plaintext": plaintext,
            "ciphertext": encrypted["ciphertext"],
            "decrypted": decrypted["plaintext"],
            "lesson": {
                "algorithm": "RSA-OAEP",
                "flow": flow,
                "encrypt": encrypted,
                "decrypt": decrypted,
            },
        }

    @staticmethod
    def hybrid_lesson(message: str) -> dict[str, object]:
        lesson = simulate_hybrid_crypto(message)
        return {
            "algorithm": "hybrid",
            "plaintext": lesson["plaintext"],
            "ciphertext": lesson["ciphertext"],
            "encrypted_key": lesson["encrypted_key"],
            "original_message": lesson["original_message"],
            "lesson": lesson,
        }
