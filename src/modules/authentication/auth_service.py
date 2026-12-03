"""Модуль аутентификации и разграничения прав доступа (AuthService)."""
from typing import Dict, Optional, Sequence
from config.settings import MAX_LOGIN_ATTEMPTS
from src.models.entities import User
from src.modules.users.user_service import UserService
from src.utils.validators import hash_password


class AuthService:
    """Сервис аутентификации пользователей, контроля попыток и проверки прав."""

    def __init__(self, user_service: UserService) -> None:
        self._user_service = user_service
        self._failed_attempts: Dict[str, int] = {}
        self._current_user: Optional[User] = None

    def login(self, email: str, password: str) -> User:
        if not email or not password:
            raise ValueError("Логин и пароль должны быть заполнены.")

        clean_email = email.strip().lower()
        attempts = self._failed_attempts.get(clean_email, 0)
        if attempts >= MAX_LOGIN_ATTEMPTS:
            raise PermissionError("Учётная запись заблокирована из-за превышения попыток входа.")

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

    def require_role(self, allowed_roles: Sequence[str]) -> User:
        if not self._current_user:
            raise PermissionError("Требуется авторизация в системе.")
        if self._current_user.role not in allowed_roles:
            raise PermissionError(
                f"Недостаточно прав. Требуется одна из ролей: {', '.join(allowed_roles)}."
            )
        return self._current_user

    @property
    def current_user(self) -> Optional[User]:
        return self._current_user
