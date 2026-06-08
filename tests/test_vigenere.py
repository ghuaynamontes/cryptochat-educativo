import unittest

from crypto.vigenere import (
    VigenereValidationError,
    decrypt_vigenere,
    encrypt_vigenere,
    explain_vigenere,
)


class VigenereTestCase(unittest.TestCase):
    def test_encrypt_cisco_example(self):
        self.assertEqual(encrypt_vigenere("HELLO", "TCPIP"), "AGATD")

    def test_decrypt_cisco_example(self):
        self.assertEqual(decrypt_vigenere("AGATD", "TCPIP"), "HELLO")

    def test_ignores_spaces_and_case(self):
        self.assertEqual(encrypt_vigenere("hello world", "tcp ip"), "AGATDPQGTS")

    def test_explanation_contains_table_and_flow(self):
        lesson = explain_vigenere("HELLO", "TCPIP")
        self.assertEqual(lesson["key_stream"], "TCPIP")
        self.assertEqual(len(lesson["table"]), 5)
        self.assertEqual(lesson["flow"][2]["value"], "AGATD")

    def test_rejects_non_latin_lab_characters(self):
        with self.assertRaises(VigenereValidationError):
            encrypt_vigenere("HOLA!", "TCPIP")


if __name__ == "__main__":
    unittest.main()
