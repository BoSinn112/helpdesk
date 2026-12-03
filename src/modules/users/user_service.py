"""Модуль управления пользователями (User Management)."""
from typing import Dict, List, Optional
from config.settings import ALLOWED_ROLES, MIN_PASSWORD_LENGTH
from src.models.entities import User
from src.utils.validators import hash_password, is_valid_email, validate_non_empty


class UserService:
    """Сервис регистрации, поиска и управления ролями пользователей."""

    def __init__(self) -> None:
        self._users: Dict[int, User] = {}
        self._next_id: int = 1

    def create_user(self, full_name: str, email: str, password: str, role: str = "Инициатор") -> User:
        clean_name = validate_non_empty(full_name, "ФИО", min_len=2)
        if not is_valid_email(email):
            raise ValueError("Некорректный формат e-mail.")
        clean_email = email.strip().lower()

        if any(u.email == clean_email for u in self._users.values()):
            raise ValueError(f"Пользователь с e-mail '{clean_email}' уже существует.")

        if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
            raise ValueError(f"Пароль должен быть не короче {MIN_PASSWORD_LENGTH} символов.")

        if role not in ALLOWED_ROLES:
            raise ValueError(f"Недопустимая роль: {role}")

        user = User(
            user_id=self._next_id,
            full_name=clean_name,
            email=clean_email,
            password_hash=hash_password(password),
            role=role,
        )
        self._users[self._next_id] = user
        self._next_id += 1
        return user

    def get_by_email(self, email: str) -> Optional[User]:
        clean_email = email.strip().lower()
        for user in self._users.values():
            if user.email == clean_email:
                return user
        return None

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self._users.get(user_id)

    def change_role(self, user_id: int, new_role: str) -> User:
        if new_role not in ALLOWED_ROLES:
            raise ValueError(f"Недопустимая роль: {new_role}")
        user = self.get_by_id(user_id)
        if not user:
            raise KeyError(f"Пользователь с ID={user_id} не найден.")
        user.role = new_role
        return user

    def list_users(self) -> List[User]:
        return list(self._users.values())
