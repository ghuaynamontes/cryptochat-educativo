import unittest

from app import create_app, socketio
from services.chat_service import ChatCryptoService


class ChatCryptoTestCase(unittest.TestCase):
    def test_vigenere_chat_message_shape(self):
        message = ChatCryptoService.encrypt_message(
            sender="A",
            recipient="B",
            text="HOLA MUNDO",
            algorithm="vigenere",
            vigenere_key="TCPIP",
        )

        self.assertEqual(message["sender_label"], "Usuario A")
        self.assertEqual(message["recipient_label"], "Usuario B")
        self.assertEqual(message["algorithm_label"], "Vigenere")
        self.assertIn("original_text", message)
        self.assertIn("encrypted_text", message)
        self.assertIn("attacker_ciphertext", message)
        self.assertIn("time", message)
        self.assertNotIn("lesson", message)

    def test_hybrid_chat_message_contains_ciphertext_and_key(self):
        message = ChatCryptoService.encrypt_message(
            sender="B",
            recipient="A",
            text="Mensaje hibrido",
            algorithm="hybrid",
        )

        self.assertEqual(message["algorithm_label"], "RSA + AES")
        self.assertIn("Ciphertext:", message["encrypted_text"])
        self.assertIn("Encrypted Key:", message["encrypted_text"])
        self.assertNotIn("Encrypted Key:", message["attacker_ciphertext"])
        self.assertNotIn("PRIVATE KEY", str(message))

    def test_socket_chat_message_event(self):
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
        received = client.get_received()
        events = [item for item in received if item["name"] == "chat_message"]

        self.assertTrue(events)
        payload = events[-1]["args"][0]
        self.assertEqual(payload["sender"], "A")
        self.assertEqual(payload["recipient"], "B")
        self.assertEqual(payload["original_text"], "HOLA")
        self.assertEqual(payload["algorithm_label"], "Vigenere")

    def test_socket_hacker_intercept_contains_only_ciphertext(self):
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
        received = client.get_received()
        events = [item for item in received if item["name"] == "hacker_intercept"]

        self.assertTrue(events)
        payload = events[-1]["args"][0]
        self.assertEqual(set(payload.keys()), {"ciphertext"})
        self.assertNotEqual(payload["ciphertext"], "HOLA")

    def test_chat_page_has_hacker_view_tab(self):
        app = create_app("testing")
        client = app.test_client()
        html = client.get("/chat").get_data(as_text=True)

        self.assertIn("Hacker View", html)
        self.assertIn("hackerMessages", html)


if __name__ == "__main__":
    unittest.main()
