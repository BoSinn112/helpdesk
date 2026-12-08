"""Модуль управления пользователями, ролями и справочником категорий (UserService)."""
from typing import Dict, List, Optional
from config.settings import (
    ALLOWED_ROLES,
    DEFAULT_CATEGORIES,
    MAX_NAME_LENGTH,
    MAX_PASSWORD_LENGTH,
    MIN_NAME_LENGTH,
    MIN_PASSWORD_LENGTH,
)
from src.exceptions import BusinessRuleError, NotFoundError, ValidationError
from src.models.entities import Category, User
from src.utils.logger import setup_logger
from src.utils.validators import hash_password, is_valid_email, validate_positive_int, validate_string_length

logger = setup_logger("HelpDesk.Users")


class UserService:
    """Сервис регистрации, поиска, блокировки пользователей и управления категориями."""

    def __init__(self) -> None:
        self._users: Dict[int, User] = {}
        self._next_user_id: int = 1
        self._categories: Dict[int, Category] = {}
        self._next_cat_id: int = 1
        for cat_name in DEFAULT_CATEGORIES:
            self.add_category(cat_name, sla_hours=24)

    def create_user(self, full_name: str, email: str, password: str, role: str = "Инициатор") -> User:
        clean_name = validate_string_length(full_name, "ФИО", MIN_NAME_LENGTH, MAX_NAME_LENGTH)

        if not isinstance(email, str) or not is_valid_email(email):
            logger.warning("Попытка регистрации с некорректным форматом e-mail")
            raise ValidationError("Укажите корректный адрес электронной почты (например, user@company.ru).", field="email")
        clean_email = email.strip().lower()

        if any(u.email == clean_email for u in self._users.values()):
            logger.warning(f"Попытка регистрации дубликата e-mail: {clean_email}")
            raise BusinessRuleError(f"Пользователь с e-mail '{clean_email}' уже зарегистрирован.")

        if not isinstance(password, str) or len(password.strip()) < MIN_PASSWORD_LENGTH or len(password) > MAX_PASSWORD_LENGTH:
            logger.warning(f"Нарушение требований к паролю при регистрации {clean_email}")
            raise ValidationError(
                f"Пароль должен содержать от {MIN_PASSWORD_LENGTH} до {MAX_PASSWORD_LENGTH} символов.",
                field="password",
            )

        if role not in ALLOWED_ROLES:
            logger.error(f"Передана недопустимая роль пользователя: {role}")
            raise ValidationError(f"Недопустимая роль пользователя: '{role}'.", field="role")

        user = User(
            user_id=self._next_user_id,
            full_name=clean_name,
            email=clean_email,
            password_hash=hash_password(password),
            role=role,
        )
        self._users[self._next_user_id] = user
        self._next_user_id += 1
        logger.info(f"Зарегистрирован пользователь ID={user.user_id} ({user.email}, роль={user.role})")
        return user

    def get_by_email(self, email: str) -> Optional[User]:
        if not isinstance(email, str):
            return None
        clean_email = email.strip().lower()
        for user in self._users.values():
            if user.email == clean_email:
                return user
        return None

    def get_by_id(self, user_id: int) -> User:
        valid_id = validate_positive_int(user_id, "ID пользователя", min_val=1, max_val=1_000_000_000)
        user = self._users.get(valid_id)
        if not user:
            logger.warning(f"Пользователь с ID={valid_id} не найден")
            raise NotFoundError(f"Пользователь с ID={valid_id} не найден.", entity="User")
        return user

    def change_role(self, user_id: int, new_role: str) -> User:
        if new_role not in ALLOWED_ROLES:
            raise ValidationError(f"Недопустимая роль: '{new_role}'.", field="role")
        user = self.get_by_id(user_id)
        user.role = new_role
        logger.info(f"Роль пользователя ID={user_id} изменена на '{new_role}'")
        return user

    def set_active_status(self, user_id: int, is_active: bool) -> User:
        user = self.get_by_id(user_id)
        user.is_active = is_active
        logger.info(f"Статус активности пользователя ID={user_id} установлен в {is_active}")
        return user

    def add_category(self, name: str, sla_hours: int = 24) -> Category:
        clean_name = validate_string_length(name, "Название категории", 2, 60)
        valid_sla = validate_positive_int(sla_hours, "SLA (часы)", min_val=1, max_val=720)
        if any(c.name.lower() == clean_name.lower() for c in self._categories.values()):
            raise BusinessRuleError(f"Категория '{clean_name}' уже существует в справочнике.")
        cat = Category(category_id=self._next_cat_id, name=clean_name, sla_hours=valid_sla)
        self._categories[self._next_cat_id] = cat
        self._next_cat_id += 1
        return cat

    def list_categories(self) -> List[Category]:
        return [c for c in self._categories.values() if c.is_active]

    def list_users(self) -> List[User]:
        return list(self._users.values())
