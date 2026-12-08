"""Иерархия пользовательских классов исключений системы HelpDesk."""
from typing import Optional


class HelpDeskError(Exception):
    """Базовое исключение предметной области информационной системы HelpDesk."""

    default_user_message = "Произошла ошибка при обработке запроса."

    def __init__(self, message: Optional[str] = None, user_message: Optional[str] = None, code: str = "HD_ERR") -> None:
        self.code = code
        self.user_message = user_message or message or self.default_user_message
        super().__init__(message or self.user_message)


class ValidationError(HelpDeskError):
    """Ошибка проверки входных данных, формата или диапазона значений."""

    default_user_message = "Проверьте корректность введённых данных."

    def __init__(self, message: str, field: Optional[str] = None, user_message: Optional[str] = None) -> None:
        self.field = field
        super().__init__(message=message, user_message=user_message or message, code="HD_VALIDATION")


class AuthenticationError(HelpDeskError):
    """Ошибка аутентификации или недостаточности прав доступа."""

    default_user_message = "Ошибка входа или недостаточно прав для выполнения операции."

    def __init__(self, message: str, user_message: Optional[str] = None) -> None:
        super().__init__(message=message, user_message=user_message or message, code="HD_AUTH")


class NotFoundError(HelpDeskError):
    """Запрашиваемый объект или запись отсутствует в системе."""

    default_user_message = "Запрашиваемый объект не найден."

    def __init__(self, message: str, entity: Optional[str] = None, user_message: Optional[str] = None) -> None:
        self.entity = entity
        super().__init__(message=message, user_message=user_message or message, code="HD_NOT_FOUND")


class BusinessRuleError(HelpDeskError):
    """Нарушение бизнес-правил или ограничений жизненного цикла заявки."""

    default_user_message = "Операция нарушает бизнес-правила системы."

    def __init__(self, message: str, user_message: Optional[str] = None) -> None:
        super().__init__(message=message, user_message=user_message or message, code="HD_BUSINESS_RULE")


class ExternalServiceError(HelpDeskError):
    """Ошибка взаимодействия с внешним компонентом, хранилищем или файловой системой."""

    default_user_message = "Временная ошибка обращения к внешнему сервису или хранилищу."

    def __init__(self, message: str, user_message: Optional[str] = None) -> None:
        super().__init__(message=message, user_message=user_message or self.default_user_message, code="HD_EXTERNAL")
