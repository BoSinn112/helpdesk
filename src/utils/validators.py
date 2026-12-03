"""Модуль валидации входных данных и хеширования паролей."""
import hashlib
import re


def hash_password(password: str) -> str:
    """Возвращает криптографический SHA-256 хеш пароля."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def is_valid_email(email: str) -> bool:
    """Проверяет синтаксическую корректность адреса электронной почты."""
    if not isinstance(email, str) or not email.strip():
        return False
    return bool(re.match(r"^[\w.-]+@[\w.-]+\.[a-zA-Z]{2,}$", email.strip()))


def validate_non_empty(value: str, field_name: str, min_len: int = 3) -> str:
    """Проверяет, что строковое значение не пустое (после trim) и не короче min_len."""
    if value is None or not isinstance(value, str):
        raise ValueError(f"Поле '{field_name}' должно быть непустой строкой.")
    cleaned = value.strip()
    if len(cleaned) < min_len:
        raise ValueError(f"Поле '{field_name}' должно содержать не менее {min_len} символов.")
    return cleaned
