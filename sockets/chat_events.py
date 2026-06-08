from __future__ import annotations

from flask_socketio import emit

from services.chat_service import ChatCryptoService
from services.history_service import HistoryService


def register_chat_events(socketio):
    @socketio.on("connect")
    def handle_connect():
        emit("system", {"message": "Conectado al laboratorio CryptoChat."})

    @socketio.on("send_chat_message")
    def handle_chat_message(payload):
        payload = payload or {}
        sender = payload.get("sender", "A")
        recipient = "B" if sender == "A" else "A"

        try:
            message = ChatCryptoService.encrypt_message(
                sender=sender,
                recipient=recipient,
                text=payload.get("text", ""),
                algorithm=payload.get("algorithm", "vigenere"),
                vigenere_key=payload.get("vigenere_key", "TCPIP"),
            )
        except ValueError as exc:
            emit("chat_error", {"error": str(exc), "sender": sender})
            return

        try:
            HistoryService.record_message(
                algorithm=str(message["algorithm"]),
                sender=str(message["sender_label"]),
                recipient=str(message["recipient_label"]),
                ciphertext=str(message["attacker_ciphertext"]),
            )
        except ValueError as exc:
            emit("chat_error", {"error": str(exc), "sender": sender})
            return

        emit("chat_message", message, broadcast=True)
        emit("hacker_intercept", {"ciphertext": message["attacker_ciphertext"]}, broadcast=True)

    @socketio.on("encrypt_message")
    def handle_legacy_encrypt_message(payload):
        payload = payload or {}
        try:
            message = ChatCryptoService.encrypt_message(
                sender="A",
                recipient="B",
                text=payload.get("text", ""),
                algorithm=payload.get("algorithm", "vigenere"),
                vigenere_key=payload.get("key", "TCPIP"),
            )
        except ValueError as exc:
            emit("crypto_error", {"error": str(exc)})
            return

        emit("encrypted_message", message, broadcast=True)
