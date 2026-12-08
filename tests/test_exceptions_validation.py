"""Проверка обработки исключительных ситуаций и валидации данных (День 7)."""
import unittest
from src.exceptions import (
    AuthenticationError,
    BusinessRuleError,
    ExternalServiceError,
    NotFoundError,
    ValidationError,
)
from src.services.application import HelpDeskApplication


class TestExceptionsAndValidation(unittest.TestCase):
    def setUp(self) -> None:
        self.app = HelpDeskApplication()
        self.app.seed_initial_data()
        user = self.app.auth_service.login("ivanov@company.ru", "pass1234")
        self.ticket = self.app.ticket_service.create_ticket(
            user.user_id,
            "Не работает корпоративный VPN",
            "Ошибка подключения к шлюзу",
            "Сеть и VPN",
            "Высокий",
        )
        self.app.auth_service.logout()

    def test_01_empty_input_raises_validation_error(self) -> None:
        with self.assertRaises(ValidationError):
            self.app.user_service.create_user("   ", "new@company.ru", "pass1234")

    def test_02_wrong_type_raises_validation_error(self) -> None:
        with self.assertRaises(ValidationError):
            self.app.ticket_service.attach_file(self.ticket.ticket_id, "doc.pdf", "not_an_int")  # type: ignore

    def test_03_out_of_range_raises_validation_error(self) -> None:
        with self.assertRaises(ValidationError):
            self.app.ticket_service.attach_file(self.ticket.ticket_id, "huge_dump.zip", 20_000)

    def test_04_invalid_email_format_raises_validation_error(self) -> None:
        with self.assertRaises(ValidationError):
            self.app.user_service.create_user("Тест Пользователь", "invalid-email", "pass1234")

    def test_05_missing_entity_raises_not_found_error(self) -> None:
        with self.assertRaises(NotFoundError):
            self.app.ticket_service.get_ticket(9999)

    def test_06_unauthorized_or_wrong_role_raises_auth_error(self) -> None:
        self.app.auth_service.login("ivanov@company.ru", "pass1234")
        with self.assertRaises(AuthenticationError):
            self.app.auth_service.require_role(["Администратор"])

    def test_07_invalid_status_transition_raises_business_rule_error(self) -> None:
        with self.assertRaises(BusinessRuleError):
            self.app.ticket_service.change_status(self.ticket.ticket_id, "Закрыта")

    def test_08_external_file_error_raises_external_service_error(self) -> None:
        with self.assertRaises(ExternalServiceError):
            self.app.export_snapshot("/nonexistent_dir_xyz/snapshot.txt")


if __name__ == "__main__":
    unittest.main(verbosity=2)
