from __future__ import annotations

from datetime import datetime

from crypto.vigenere import VigenereValidationError
from services.crypto_service import CryptoService


CHAT_ALGORITHMS = {
    "vigenere": "Vigenere",
    "aes-256-cbc": "AES-256",
    "rsa-oaep": "RSA",
    "hybrid": "RSA + AES",
}


class ChatCryptoService:
    @staticmethod
    def encrypt_message(
        sender: str,
        recipient: str,
        text: str,
        algorithm: str,
        vigenere_key: str = "TCPIP",
    ) -> dict[str, object]:
        if sender not in ("A", "B"):
            raise ValueError("El remitente debe ser Usuario A o Usuario B.")
        if recipient not in ("A", "B") or recipient == sender:
            raise ValueError("El destinatario del chat no es valido.")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("El mensaje no puede estar vacio.")
        if algorithm not in CHAT_ALGORITHMS:
            raise ValueError("Algoritmo de chat no soportado.")

        original_text = text.strip()
        encrypted_text: str
        attacker_ciphertext: str

        if algorithm == "vigenere":
            try:
                result = CryptoService.vigenere_lesson(original_text, vigenere_key, "encrypt")
            except VigenereValidationError as exc:
                raise ValueError(str(exc)) from exc
            encrypted_text = str(result["ciphertext"])
            attacker_ciphertext = encrypted_text
        elif algorithm == "aes-256-cbc":
            result = CryptoService.aes_encrypt_lesson(original_text)
            encrypted_text = str(result["ciphertext"])
            attacker_ciphertext = encrypted_text
        elif algorithm == "rsa-oaep":
            keypair = CryptoService.rsa_keypair()
            result = CryptoService.rsa_encrypt_lesson(
                original_text,
                key_id=str(keypair["key_id"]),
            )
            encrypted_text = str(result["ciphertext"])
            attacker_ciphertext = encrypted_text
        else:
            result = CryptoService.hybrid_lesson(original_text)
            encrypted_text = (
                f"Ciphertext: {result['ciphertext']}\n"
                f"Encrypted Key: {result['encrypted_key']}"
            )
            attacker_ciphertext = str(result["ciphertext"])

        return {
            "sender": sender,
            "recipient": recipient,
            "sender_label": f"Usuario {sender}",
            "recipient_label": f"Usuario {recipient}",
            "original_text": original_text,
            "encrypted_text": encrypted_text,
            "algorithm": algorithm,
            "algorithm_label": CHAT_ALGORITHMS[algorithm],
            "time": datetime.now().strftime("%H:%M:%S"),
            "attacker_ciphertext": attacker_ciphertext,
        }
