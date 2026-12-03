"""Конфигурация приложения HelpDesk."""

APP_NAME = "HelpDesk Support System"
MAX_LOGIN_ATTEMPTS = 5
MIN_PASSWORD_LENGTH = 6
ALLOWED_PRIORITIES = ("Низкий", "Средний", "Высокий", "Критический")
ALLOWED_STATUSES = ("Новая", "В работе", "На доработке", "Выполнена", "Закрыта", "Отменена")
ALLOWED_ROLES = ("Инициатор", "Специалист ТП", "Диспетчер", "Администратор")
