import base64
import unittest

from crypto.aes import AES_BLOCK_SIZE_BYTES, AES_KEY_SIZE_BYTES
from crypto.hybrid import simulate_hybrid_crypto


class HybridCryptoTestCase(unittest.TestCase):
    def test_hybrid_round_trip(self):
        lesson = simulate_hybrid_crypto("Mensaje hibrido")

        self.assertEqual(lesson["algorithm"], "AES-256-CBC + RSA-OAEP")
        self.assertEqual(lesson["plaintext"], "Mensaje hibrido")
        self.assertEqual(lesson["original_message"], "Mensaje hibrido")
        self.assertEqual(lesson["aes_key_base64"], lesson["decrypted_key_base64"])

    def test_transmission_contains_ciphertext_encrypted_key_and_iv(self):
        lesson = simulate_hybrid_crypto("Mensaje hibrido")
        labels = [item["label"] for item in lesson["transmission"]]

        self.assertEqual(labels, ["Ciphertext", "Encrypted Key", "IV"])
        self.assertEqual(len(base64.b64decode(lesson["aes_key_base64"])), AES_KEY_SIZE_BYTES)
        self.assertEqual(len(base64.b64decode(lesson["iv"])), AES_BLOCK_SIZE_BYTES)
        self.assertGreater(len(base64.b64decode(lesson["encrypted_key"])), AES_KEY_SIZE_BYTES)

    def test_visual_flows_match_required_steps(self):
        lesson = simulate_hybrid_crypto("Mensaje hibrido")

        self.assertEqual([item["label"] for item in lesson["message_flow"]], [
            "Mensaje",
            "AES Encrypt",
            "Ciphertext",
        ])
        self.assertEqual([item["label"] for item in lesson["key_flow"]], [
            "AES Key",
            "RSA Encrypt",
            "Encrypted Key",
        ])
        self.assertEqual([item["label"] for item in lesson["receive_flow"]], [
            "Transmision",
            "RSA Decrypt Key",
            "AES Decrypt Message",
            "Mensaje Original",
        ])

    def test_rejects_empty_message(self):
        with self.assertRaises(ValueError):
            simulate_hybrid_crypto("")


if __name__ == "__main__":
    unittest.main()
