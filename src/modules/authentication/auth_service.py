"""Модуль аутентификации и разграничения прав доступа (AuthService)."""
from typing import Dict, Optional, Sequence
from config.settings import MAX_LOGIN_ATTEMPTS
from src.exceptions import AuthenticationError, ValidationError
from src.models.entities import User
from src.modules.users.user_service import UserService
from src.utils.logger import setup_logger
from src.utils.validators import hash_password, is_valid_email

logger = setup_logger("HelpDesk.Auth")


class AuthService:
    """Сервис аутентификации пользователей, контроля попыток и проверки прав."""

    def __init__(self, user_service: UserService) -> None:
        self._user_service = user_service
        self._failed_attempts: Dict[str, int] = {}
        self._current_user: Optional[User] = None

    def login(self, email: str, password: str) -> User:
        if not isinstance(email, str) or not isinstance(password, str):
            logger.warning("Передан некорректный тип данных в методе login")
            raise ValidationError("Логин и пароль должны быть строками.", field="credentials")
        if not email.strip() or not password.strip():
            logger.warning("Попытка входа с пустыми учётными данными")
            raise ValidationError("Логин и пароль не должны быть пустыми.", field="credentials")
        if not is_valid_email(email):
            logger.warning("Попытка входа с некорректным форматом e-mail")
            raise ValidationError("Некорректный формат адреса электронной почты.", field="email")

        clean_email = email.strip().lower()
        attempts = self._failed_attempts.get(clean_email, 0)
        if attempts >= MAX_LOGIN_ATTEMPTS:
            logger.error(f"Учётная запись {clean_email} заблокирована после {attempts} неудачных попыток входа")
            raise AuthenticationError("Учётная запись временно заблокирована из-за превышения числа попыток входа.")

        user = self._user_service.get_by_email(clean_email)
        if not user:
            self._failed_attempts[clean_email] = attempts + 1
            logger.warning(f"Попытка входа несуществующего пользователя {clean_email} (попытка {attempts + 1})")
            raise AuthenticationError("Неверный логин или пароль.")

        if not user.is_active:
            logger.warning(f"Попытка входа в заблокированную учётную запись {clean_email}")
            raise AuthenticationError("Учётная запись отключена администратором.")

        if user.password_hash != hash_password(password):
            self._failed_attempts[clean_email] = attempts + 1
            logger.warning(f"Неверный пароль для пользователя {clean_email} (попытка {attempts + 1})")
            raise AuthenticationError("Неверный логин или пароль.")

        self._failed_attempts[clean_email] = 0
        self._current_user = user
        logger.info(f"Пользователь {clean_email} успешно вошёл в систему (роль={user.role})")
        return user

    def logout(self) -> None:
        if self._current_user:
            logger.info(f"Пользователь {self._current_user.email} завершил сессию")
        self._current_user = None

    def require_role(self, allowed_roles: Sequence[str]) -> User:
        if not self._current_user:
            logger.warning("Попытка выполнения защищённого действия без авторизации")
            raise AuthenticationError("Для выполнения операции требуется авторизация в системе.")
        if self._current_user.role not in allowed_roles:
            logger.warning(
                f"Отказ в доступе пользователю {self._current_user.email} (роль={self._current_user.role})"
            )
            raise AuthenticationError(
                f"Недостаточно прав для выполнения операции. Требуется роль: {', '.join(allowed_roles)}."
            )
        return self._current_user

    @property
    def current_user(self) -> Optional[User]:
        return self._current_user
