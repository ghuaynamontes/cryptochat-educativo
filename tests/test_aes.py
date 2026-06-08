import base64
import unittest

from crypto.aes import AES_BLOCK_SIZE_BYTES, AES_KEY_SIZE_BYTES, decrypt_aes, encrypt_aes


class AesTestCase(unittest.TestCase):
    def test_encrypt_generates_aes_256_cbc_lesson(self):
        lesson = encrypt_aes("Mensaje educativo AES")

        self.assertEqual(lesson["algorithm"], "AES-256-CBC")
        self.assertEqual(lesson["mode"], "CBC")
        self.assertEqual(lesson["key_size_bits"], 256)
        self.assertEqual(len(base64.b64decode(lesson["key_base64"])), AES_KEY_SIZE_BYTES)
        self.assertEqual(len(base64.b64decode(lesson["iv"])), AES_BLOCK_SIZE_BYTES)
        self.assertEqual(len(base64.b64decode(lesson["base64_result"])) % AES_BLOCK_SIZE_BYTES, 0)
        self.assertEqual([item["label"] for item in lesson["flow"]], [
            "Texto Plano",
            "Padding",
            "AES Encrypt",
            "Ciphertext",
            "Base64",
        ])

    def test_decrypt_round_trip(self):
        lesson = encrypt_aes("Texto secreto")
        result = decrypt_aes(lesson["base64_result"], lesson["key_base64"], lesson["iv"])

        self.assertEqual(result["plaintext"], "Texto secreto")
        self.assertEqual(result["technical"][0]["value"], "AES-256-CBC")

    def test_encryption_generates_fresh_key_and_iv(self):
        first = encrypt_aes("Mismo texto")
        second = encrypt_aes("Mismo texto")

        self.assertNotEqual(first["key_base64"], second["key_base64"])
        self.assertNotEqual(first["iv"], second["iv"])
        self.assertNotEqual(first["base64_result"], second["base64_result"])

    def test_decrypt_rejects_invalid_key_size(self):
        lesson = encrypt_aes("Texto secreto")

        with self.assertRaises(ValueError):
            decrypt_aes(lesson["base64_result"], base64.b64encode(b"short").decode("ascii"), lesson["iv"])


if __name__ == "__main__":
    unittest.main()
