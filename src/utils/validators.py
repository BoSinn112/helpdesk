"""Вспомогательные функции валидации и хеширования."""
import hashlib
import re


def hash_password(password: str) -> str:
    """Возвращает SHA-256 хеш пароля."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def is_valid_email(email: str) -> bool:
    """Проверяет корректность формата электронной почты."""
    if not isinstance(email, str):
        return False
    return bool(re.match(r"^[\w.-]+@[\w.-]+\.[a-zA-Z]{2,}$", email.strip()))


def validate_non_empty(value: str, field_name: str, min_len: int = 3) -> str:
    """Проверяет, что строковое поле заполнено и имеет минимальную длину."""
    if not isinstance(value, str) or len(value.strip()) < min_len:
        raise ValueError(f"Поле '{field_name}' должно содержать не менее {min_len} символов.")
    return value.strip()
