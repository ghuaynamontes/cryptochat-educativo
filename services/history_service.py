from __future__ import annotations

from models import db
from models.message import Message


ALLOWED_HISTORY_ALGORITHMS = {
    "vigenere",
    "aes-256-cbc",
    "rsa-oaep",
    "hybrid",
}

MAX_HISTORY_LIMIT = 100


class HistoryService:
    @staticmethod
    def record_message(
        algorithm: str,
        sender: str,
        recipient: str,
        ciphertext: str,
    ) -> Message:
        algorithm = (algorithm or "").strip()
        sender = (sender or "").strip()
        recipient = (recipient or "").strip()
        ciphertext = (ciphertext or "").strip()

        if algorithm not in ALLOWED_HISTORY_ALGORITHMS:
            raise ValueError("Algoritmo no permitido para historial.")
        if not sender or len(sender) > 80:
            raise ValueError("Emisor invalido para historial.")
        if not recipient or len(recipient) > 80:
            raise ValueError("Receptor invalido para historial.")
        if not ciphertext:
            raise ValueError("Ciphertext no puede estar vacio.")
        if "PRIVATE KEY" in ciphertext.upper():
            raise ValueError("El historial no acepta claves privadas.")

        message = Message(
            algorithm=algorithm,
            sender=sender,
            recipient=recipient,
            ciphertext=ciphertext,
            plaintext=None,
            lesson=None,
        )
        db.session.add(message)
        db.session.commit()
        return message

    @staticmethod
    def list_history(
        algorithm: str | None = None,
        sender: str | None = None,
        recipient: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, object]]:
        limit = max(1, min(int(limit), MAX_HISTORY_LIMIT))
        query = Message.query

        if algorithm:
            algorithm = algorithm.strip()
            if algorithm not in ALLOWED_HISTORY_ALGORITHMS:
                raise ValueError("Algoritmo de consulta no permitido.")
            query = query.filter(Message.algorithm == algorithm)

        if sender:
            query = query.filter(Message.sender == sender.strip())

        if recipient:
            query = query.filter(Message.recipient == recipient.strip())

        return [
            message.to_dict()
            for message in query.order_by(Message.created_at.desc()).limit(limit).all()
        ]
