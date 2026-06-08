from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Literal


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHABET_SIZE = len(ALPHABET)
Mode = Literal["encrypt", "decrypt"]


class VigenereValidationError(ValueError):
    """Raised when text or key cannot be represented in the Cisco-style lab."""


@dataclass(frozen=True)
class VigenereStep:
    position: int
    text: str
    text_value: int
    key: str
    key_value: int
    operation: str
    result: str
    result_value: int

    def to_dict(self) -> dict[str, int | str]:
        return asdict(self)


def _normalize_phrase(value: str, field_name: str, allow_spaces: bool = True) -> str:
    if not isinstance(value, str):
        raise VigenereValidationError(f"{field_name} debe ser texto.")

    normalized = value.replace(" ", "").upper() if allow_spaces else value.upper()
    if not normalized:
        raise VigenereValidationError(f"{field_name} no puede estar vacio.")

    invalid = sorted({char for char in normalized if char not in ALPHABET})
    if invalid:
        joined = ", ".join(invalid)
        raise VigenereValidationError(
            f"{field_name} solo acepta letras A-Z y espacios. Caracteres no validos: {joined}"
        )

    return normalized


def _repeat_key(key: str, target_length: int) -> str:
    repetitions = (target_length // len(key)) + 1
    return (key * repetitions)[:target_length]


def clean_text(text: str) -> str:
    """Return uppercase A-Z text without spaces, matching common Cisco labs."""
    return _normalize_phrase(text, "Texto", allow_spaces=True)


def clean_key(key: str) -> str:
    return _normalize_phrase(key, "Clave", allow_spaces=True)


def key_stream_for(text: str, key: str) -> str:
    normalized_text = clean_text(text)
    normalized_key = clean_key(key)
    return _repeat_key(normalized_key, len(normalized_text))


def _shift(text_char: str, key_char: str, mode: Mode) -> tuple[str, int, str]:
    text_value = ALPHABET.index(text_char)
    key_value = ALPHABET.index(key_char)

    if mode == "encrypt":
        result_value = (text_value + key_value) % ALPHABET_SIZE
        operation = f"({text_value} + {key_value}) mod 26"
    else:
        result_value = (text_value - key_value) % ALPHABET_SIZE
        operation = f"({text_value} - {key_value}) mod 26"

    return ALPHABET[result_value], result_value, operation


def build_vigenere_steps(text: str, key: str, mode: Mode = "encrypt") -> list[VigenereStep]:
    if mode not in ("encrypt", "decrypt"):
        raise VigenereValidationError("Modo no soportado para Vigenere.")

    normalized_text = clean_text(text)
    normalized_key = clean_key(key)
    stream = _repeat_key(normalized_key, len(normalized_text))

    steps: list[VigenereStep] = []
    for index, (text_char, key_char) in enumerate(zip(normalized_text, stream), start=1):
        result_char, result_value, operation = _shift(text_char, key_char, mode)
        steps.append(
            VigenereStep(
                position=index,
                text=text_char,
                text_value=ALPHABET.index(text_char),
                key=key_char,
                key_value=ALPHABET.index(key_char),
                operation=operation,
                result=result_char,
                result_value=result_value,
            )
        )

    return steps


def encrypt_vigenere(text: str, key: str) -> str:
    return "".join(step.result for step in build_vigenere_steps(text, key, "encrypt"))


def decrypt_vigenere(text: str, key: str) -> str:
    return "".join(step.result for step in build_vigenere_steps(text, key, "decrypt"))


def explain_vigenere(text: str, key: str, mode: Mode = "encrypt") -> dict[str, object]:
    normalized_text = clean_text(text)
    normalized_key = clean_key(key)
    stream = _repeat_key(normalized_key, len(normalized_text))
    steps = build_vigenere_steps(normalized_text, normalized_key, mode)
    result = "".join(step.result for step in steps)

    return {
        "mode": mode,
        "input": normalized_text,
        "key": normalized_key,
        "key_stream": stream,
        "result": result,
        "table": [step.to_dict() for step in steps],
        "flow": [
            {"label": "Texto Plano" if mode == "encrypt" else "Texto Cifrado", "value": normalized_text},
            {"label": "Aplicacion de Clave", "value": stream},
            {"label": "Texto Cifrado" if mode == "encrypt" else "Texto Plano", "value": result},
        ],
    }
