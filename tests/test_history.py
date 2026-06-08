import unittest

from app import create_app, socketio
from models import db
from models.message import Message
from services.history_service import HistoryService


class HistoryTestCase(unittest.TestCase):
    def test_record_message_stores_only_safe_history_fields(self):
        app = create_app("testing")

        with app.app_context():
            message = HistoryService.record_message(
                algorithm="vigenere",
                sender="Usuario A",
                recipient="Usuario B",
                ciphertext="AQAI",
            )
            stored = db.session.get(Message, message.id)

            self.assertIsNone(stored.plaintext)
            self.assertIsNone(stored.lesson)
            self.assertEqual(stored.sender, "Usuario A")
            self.assertEqual(stored.recipient, "Usuario B")
            self.assertEqual(stored.ciphertext, "AQAI")

    def test_history_api_returns_safe_rows(self):
        app = create_app("testing")

        with app.app_context():
            HistoryService.record_message("aes-256-cbc", "Usuario A", "Usuario B", "cipher")

        client = app.test_client()
        response = client.get("/api/history?algorithm=aes-256-cbc")
        row = response.json["history"][0]

        self.assertEqual(response.status_code, 200)
        self.assertEqual(row["algorithm"], "aes-256-cbc")
        self.assertIn("ciphertext", row)
        self.assertNotIn("plaintext", row)
        self.assertNotIn("lesson", row)

    def test_chat_socket_writes_history(self):
        app = create_app("testing")
        client = socketio.test_client(app)

        client.emit(
            "send_chat_message",
            {
                "sender": "A",
                "text": "HOLA",
                "algorithm": "vigenere",
                "vigenere_key": "TCPIP",
            },
        )

        with app.app_context():
            stored = Message.query.order_by(Message.created_at.desc()).first()
            self.assertEqual(stored.sender, "Usuario A")
            self.assertEqual(stored.recipient, "Usuario B")
            self.assertEqual(stored.algorithm, "vigenere")
            self.assertIsNone(stored.plaintext)
            self.assertIsNone(stored.lesson)

    def test_rejects_private_key_material(self):
        app = create_app("testing")

        with app.app_context():
            with self.assertRaises(ValueError):
                HistoryService.record_message(
                    "rsa-oaep",
                    "Usuario A",
                    "Usuario B",
                    "-----BEGIN PRIVATE KEY-----",
                )


if __name__ == "__main__":
    unittest.main()
