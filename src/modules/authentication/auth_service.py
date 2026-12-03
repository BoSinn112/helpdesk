"""Модуль аутентификации и проверки прав доступа (Authentication)."""
from typing import Dict, Optional
from config.settings import MAX_LOGIN_ATTEMPTS
from src.models.entities import User
from src.modules.users.user_service import UserService
from src.utils.validators import hash_password


class AuthService:
    """Сервис входа пользователей в систему и управления сессиями."""

    def __init__(self, user_service: UserService) -> None:
        self._user_service = user_service
        self._failed_attempts: Dict[str, int] = {}
        self._current_user: Optional[User] = None

    def login(self, email: str, password: str) -> User:
        if not email or not password:
            raise ValueError("Логин и пароль не могут быть пустыми.")

        clean_email = email.strip().lower()
        attempts = self._failed_attempts.get(clean_email, 0)
        if attempts >= MAX_LOGIN_ATTEMPTS:
            raise PermissionError("Учётная запись временно заблокирована из-за превышения попыток входа.")

        user = self._user_service.get_by_email(clean_email)
        if not user or not user.is_active:
            self._failed_attempts[clean_email] = attempts + 1
            raise ValueError("Неверный логин или пароль.")

        if user.password_hash != hash_password(password):
            self._failed_attempts[clean_email] = attempts + 1
            raise ValueError("Неверный логин или пароль.")

        self._failed_attempts[clean_email] = 0
        self._current_user = user
        return user

    def logout(self) -> None:
        self._current_user = None

    @property
    def current_user(self) -> Optional[User]:
        return self._current_user
