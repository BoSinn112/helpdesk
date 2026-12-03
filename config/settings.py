"""Конфигурация информационной системы HelpDesk."""

APP_NAME = "HelpDesk Support System"
APP_VERSION = "1.1.0-debugged"
MAX_LOGIN_ATTEMPTS = 5
MIN_PASSWORD_LENGTH = 6
MAX_ATTACHMENT_MB = 10
LOG_FILE_PATH = "application.log"

ALLOWED_ROLES = ("Инициатор", "Специалист ТП", "Диспетчер", "Администратор")
ALLOWED_PRIORITIES = ("Низкий", "Средний", "Высокий", "Критический")
ALLOWED_STATUSES = ("Новая", "В работе", "На доработке", "Выполнена", "Закрыта", "Отменена")
DEFAULT_CATEGORIES = ("Оргтехника", "Сеть и VPN", "Программное обеспечение", "Учётные записи")

VALID_TRANSITIONS = {
    "Новая": ("В работе", "Отменена"),
    "В работе": ("Выполнена",),
    "Выполнена": ("Закрыта", "На доработке"),
    "На доработке": ("В работе",),
    "Закрыта": (),
    "Отменена": (),
}
