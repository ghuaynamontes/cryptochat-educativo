import unittest

from crypto.rsa_crypto import (
    decrypt_rsa,
    encrypt_rsa,
    generate_private_key,
    generate_public_key,
    generate_rsa_keypair,
    get_keypair,
)


class RsaTestCase(unittest.TestCase):
    def test_generate_private_and_public_key_pem(self):
        private_key = generate_private_key()
        public_key = generate_public_key(private_key)

        self.assertIn("BEGIN PRIVATE KEY", private_key)
        self.assertIn("BEGIN PUBLIC KEY", public_key)

    def test_keypair_is_stored_in_memory(self):
        lesson = generate_rsa_keypair()
        stored = get_keypair(str(lesson["key_id"]))

        self.assertEqual(stored["public_key_pem"], lesson["public_key_pem"])
        self.assertEqual(stored["private_key_pem"], lesson["private_key_pem"])

    def test_encrypt_decrypt_round_trip(self):
        lesson = generate_rsa_keypair()
        encrypted = encrypt_rsa("Mensaje RSA", str(lesson["public_key_pem"]))
        decrypted = decrypt_rsa(str(encrypted["ciphertext"]), str(lesson["private_key_pem"]))

        self.assertEqual(encrypted["algorithm"], "RSA-OAEP")
        self.assertEqual(decrypted["plaintext"], "Mensaje RSA")

    def test_rejects_empty_message(self):
        lesson = generate_rsa_keypair()

        with self.assertRaises(ValueError):
            encrypt_rsa("", str(lesson["public_key_pem"]))


if __name__ == "__main__":
    unittest.main()
