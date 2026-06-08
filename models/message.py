from __future__ import annotations

from datetime import datetime, timezone

from models import db


class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    algorithm = db.Column(db.String(40), nullable=False)
    sender = db.Column(db.String(80), nullable=False, default="Sistema", server_default="Sistema")
    recipient = db.Column(db.String(80), nullable=False, default="Laboratorio", server_default="Laboratorio")
    plaintext = db.Column(db.Text, nullable=True)
    ciphertext = db.Column(db.Text, nullable=False)
    lesson = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", back_populates="messages")

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "algorithm": self.algorithm,
            "sender": self.sender,
            "recipient": self.recipient,
            "ciphertext": self.ciphertext,
            "created_at": self.created_at.isoformat(),
        }
