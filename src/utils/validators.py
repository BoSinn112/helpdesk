"""Модуль комплексной валидации входных данных и хеширования паролей."""
import hashlib
import re
from config.settings import MAX_NAME_LENGTH, MIN_NAME_LENGTH
from src.exceptions import ValidationError


def hash_password(password: str) -> str:
    """Возвращает криптографический SHA-256 хеш пароля."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def is_valid_email(email: str) -> bool:
    """Проверяет синтаксическую корректность формата электронной почты."""
    if not isinstance(email, str) or not email.strip():
        return False
    return bool(re.match(r"^[\w.-]+@[\w.-]+\.[a-zA-Z]{2,}$", email.strip()))


def validate_string_length(
    value: object,
    field_name: str,
    min_len: int = MIN_NAME_LENGTH,
    max_len: int = MAX_NAME_LENGTH,
) -> str:
    """Проверяет тип (str), обязательность (не пустая после strip) и диапазон длины строки."""
    if not isinstance(value, str):
        raise ValidationError(
            f"Поле '{field_name}' должно иметь строковый тип данных.",
            field=field_name,
        )
    cleaned = value.strip()
    if not cleaned:
        raise ValidationError(
            f"Поле '{field_name}' является обязательным и не может быть пустым.",
            field=field_name,
        )
    if len(cleaned) < min_len or len(cleaned) > max_len:
        raise ValidationError(
            f"Длина поля '{field_name}' должна быть от {min_len} до {max_len} символов.",
            field=field_name,
        )
    return cleaned


def validate_positive_int(value: object, field_name: str, min_val: int = 1, max_val: int = 10_485_760) -> int:
    """Проверяет, что значение — целое число (не bool) в допустимом диапазоне [min_val; max_val]."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError(
            f"Поле '{field_name}' должно быть целым числом.",
            field=field_name,
        )
    if value < min_val or value > max_val:
        raise ValidationError(
            f"Значение поля '{field_name}' должно находиться в диапазоне от {min_val} до {max_val}.",
            field=field_name,
        )
    return value
