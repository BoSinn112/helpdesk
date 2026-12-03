"""Модуль управления пользователями, ролями и справочником категорий (UserService)."""
from typing import Dict, List, Optional
from config.settings import ALLOWED_ROLES, DEFAULT_CATEGORIES, MIN_PASSWORD_LENGTH
from src.models.entities import Category, User
from src.utils.logger import setup_logger
from src.utils.validators import hash_password, is_valid_email, validate_non_empty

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
        clean_name = validate_non_empty(full_name, "ФИО", min_len=2)
        if not is_valid_email(email):
            logger.warning("Попытка регистрации с некорректным e-mail")
            raise ValueError("Некорректный формат электронной почты.")
        clean_email = email.strip().lower()

        if any(u.email == clean_email for u in self._users.values()):
            logger.warning(f"Дублирование учётной записи: {clean_email}")
            raise ValueError(f"Пользователь с e-mail '{clean_email}' уже зарегистрирован.")

        if not isinstance(password, str) or len(password.strip()) < MIN_PASSWORD_LENGTH:
            logger.warning(f"Слишком короткий или пробельный пароль для {clean_email}")
            raise ValueError(f"Пароль должен содержать не менее {MIN_PASSWORD_LENGTH} символов без учёта пробелов.")

        if role not in ALLOWED_ROLES:
            logger.error(f"Передана недопустимая роль: {role}")
            raise ValueError(f"Недопустимая роль пользователя: {role}")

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

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self._users.get(user_id)

    def change_role(self, user_id: int, new_role: str) -> User:
        if new_role not in ALLOWED_ROLES:
            raise ValueError(f"Недопустимая роль: {new_role}")
        user = self.get_by_id(user_id)
        if not user:
            raise KeyError(f"Пользователь с ID={user_id} не найден.")
        user.role = new_role
        logger.info(f"Роль пользователя ID={user_id} изменена на '{new_role}'")
        return user

    def set_active_status(self, user_id: int, is_active: bool) -> User:
        user = self.get_by_id(user_id)
        if not user:
            raise KeyError(f"Пользователь с ID={user_id} не найден.")
        user.is_active = is_active
        logger.info(f"Статус активности пользователя ID={user_id} установлен в {is_active}")
        return user

    def add_category(self, name: str, sla_hours: int = 24) -> Category:
        clean_name = validate_non_empty(name, "Название категории", min_len=2)
        if any(c.name.lower() == clean_name.lower() for c in self._categories.values()):
            raise ValueError(f"Категория '{clean_name}' уже существует.")
        cat = Category(category_id=self._next_cat_id, name=clean_name, sla_hours=sla_hours)
        self._categories[self._next_cat_id] = cat
        self._next_cat_id += 1
        return cat

    def list_categories(self) -> List[Category]:
        return [c for c in self._categories.values() if c.is_active]

    def list_users(self) -> List[User]:
        return list(self._users.values())
