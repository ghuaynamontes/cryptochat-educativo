from __future__ import annotations

from flask import Blueprint, jsonify, request

from crypto.vigenere import VigenereValidationError
from services.crypto_service import CryptoService
from services.history_service import HistoryService


api_bp = Blueprint("api", __name__)


def _payload() -> dict:
    return request.get_json(silent=True) or {}


def _error(message: str, status: int = 400):
    return jsonify({"success": False, "error": message}), status


def _positive_int(value, default: int = 50) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


@api_bp.get("/algorithms")
def algorithms():
    return jsonify({"success": True, "algorithms": CryptoService.algorithms()})


@api_bp.post("/vigenere/encrypt")
def encrypt_vigenere():
    data = _payload()
    try:
        result = CryptoService.vigenere_lesson(data.get("text", ""), data.get("key", ""), "encrypt")
    except VigenereValidationError as exc:
        return _error(str(exc))

    message = HistoryService.record_message(
        algorithm="vigenere",
        sender="Laboratorio",
        recipient="Usuario",
        ciphertext=result["ciphertext"],
    )

    return jsonify({"success": True, "message_id": message.id, **result})


@api_bp.post("/vigenere/decrypt")
def decrypt_vigenere():
    data = _payload()
    try:
        result = CryptoService.vigenere_lesson(data.get("text", ""), data.get("key", ""), "decrypt")
    except VigenereValidationError as exc:
        return _error(str(exc))

    return jsonify({"success": True, **result})


@api_bp.post("/aes/encrypt")
def encrypt_aes():
    data = _payload()
    try:
        result = CryptoService.aes_encrypt_lesson(data.get("plaintext", ""))
    except ValueError as exc:
        return _error(str(exc))

    message = HistoryService.record_message(
        algorithm="aes-256-cbc",
        sender="Laboratorio",
        recipient="Usuario",
        ciphertext=result["ciphertext"],
    )

    return jsonify({"success": True, "message_id": message.id, **result})


@api_bp.post("/aes/decrypt")
def decrypt_aes():
    data = _payload()
    try:
        lesson = CryptoService.aes_decrypt(
            data.get("base64_result") or data.get("ciphertext", ""),
            data.get("key", ""),
            data.get("iv", ""),
        )
    except Exception as exc:
        return _error(f"No se pudo descifrar AES: {exc}")

    return jsonify({"success": True, "plaintext": lesson["plaintext"], "lesson": lesson})


@api_bp.post("/rsa/keypair")
def rsa_keypair():
    data = _payload()
    try:
        bits = int(data.get("bits", 2048))
        result = CryptoService.rsa_keypair(bits)
    except ValueError as exc:
        return _error(str(exc))

    return jsonify({"success": True, **result})


@api_bp.post("/rsa/encrypt")
def encrypt_rsa():
    data = _payload()
    try:
        result = CryptoService.rsa_encrypt_lesson(
            data.get("plaintext", ""),
            data.get("public_key", ""),
            data.get("key_id", ""),
        )
    except Exception as exc:
        return _error(f"No se pudo cifrar RSA: {exc}")

    message = HistoryService.record_message(
        algorithm="rsa-oaep",
        sender="Laboratorio",
        recipient="Usuario",
        ciphertext=result["ciphertext"],
    )

    return jsonify({"success": True, "message_id": message.id, **result})


@api_bp.post("/rsa/decrypt")
def decrypt_rsa():
    data = _payload()
    try:
        lesson = CryptoService.rsa_decrypt(
            data.get("ciphertext", ""),
            data.get("private_key", ""),
            data.get("key_id", ""),
        )
    except Exception as exc:
        return _error(f"No se pudo descifrar RSA: {exc}")

    return jsonify({"success": True, "plaintext": lesson["plaintext"], "lesson": lesson})


@api_bp.post("/rsa/round-trip")
def rsa_round_trip():
    data = _payload()
    try:
        result = CryptoService.rsa_round_trip_lesson(
            data.get("plaintext", ""),
            data.get("key_id", ""),
            data.get("public_key", ""),
            data.get("private_key", ""),
        )
    except Exception as exc:
        return _error(f"No se pudo ejecutar el laboratorio RSA: {exc}")

    return jsonify({"success": True, **result})


@api_bp.post("/hybrid/simulate")
def simulate_hybrid():
    data = _payload()
    try:
        result = CryptoService.hybrid_lesson(data.get("message", ""))
    except ValueError as exc:
        return _error(str(exc))

    message = HistoryService.record_message(
        algorithm="hybrid",
        sender="Laboratorio",
        recipient="Usuario",
        ciphertext=result["ciphertext"],
    )

    return jsonify({"success": True, "message_id": message.id, **result})


@api_bp.get("/history")
def history():
    try:
        rows = HistoryService.list_history(
            algorithm=request.args.get("algorithm") or None,
            sender=request.args.get("sender") or None,
            recipient=request.args.get("recipient") or None,
            limit=_positive_int(request.args.get("limit"), 50),
        )
    except ValueError as exc:
        return _error(str(exc))

    return jsonify({"success": True, "history": rows})
