"""Интеграционные и модульные тесты приложения HelpDesk."""
import unittest
from src.services.application import HelpDeskApplication


class TestHelpDeskIntegration(unittest.TestCase):
    def setUp(self) -> None:
        self.app = HelpDeskApplication()
        self.app.seed_initial_data()

    def test_01_app_initialization(self) -> None:
        self.assertEqual(len(self.app.user_service.list_users()), 4)
        self.assertGreaterEqual(len(self.app.user_service.list_categories()), 4)

    def test_02_auth_and_role_check(self) -> None:
        user = self.app.auth_service.login("ivanov@company.ru", "pass1234")
        self.assertEqual(user.role, "Инициатор")
        with self.assertRaises(PermissionError):
            self.app.auth_service.require_role(("Администратор",))

    def test_03_create_ticket_and_attachment(self) -> None:
        user = self.app.auth_service.login("ivanov@company.ru", "pass1234")
        t = self.app.ticket_service.create_ticket(user.user_id, "Сбой 1С", "Не открывается база", "Программное обеспечение")
        att = self.app.ticket_service.attach_file(t.ticket_id, "screen.png", 512)
        self.assertEqual(t.status, "Новая")
        self.assertEqual(att.file_name, "screen.png")

    def test_04_invalid_status_transition_blocked(self) -> None:
        user = self.app.auth_service.login("ivanov@company.ru", "pass1234")
        t = self.app.ticket_service.create_ticket(user.user_id, "Ошибка сети", "Нет доступа в интернет", "Сеть и VPN")
        with self.assertRaises(ValueError):
            self.app.ticket_service.change_status(t.ticket_id, "Закрыта")

    def test_05_full_end_to_end_integration(self) -> None:
        u = self.app.auth_service.login("ivanov@company.ru", "pass1234")
        t = self.app.ticket_service.create_ticket(u.user_id, "Замена картриджа", "Закончился тонер", "Оргтехника")
        eng = self.app.user_service.get_by_email("petrov@company.ru")
        self.app.ticket_service.assign_engineer(t.ticket_id, eng.user_id)
        self.app.ticket_service.add_comment(t.ticket_id, eng.user_id, "Картридж заменён.")
        self.app.ticket_service.change_status(t.ticket_id, "Выполнена")
        self.app.ticket_service.change_status(t.ticket_id, "Закрыта")
        summary = self.app.report_service.get_dashboard_summary()
        self.assertEqual(summary["total_tickets"], 1)
        self.assertEqual(summary["by_status"]["Закрыта"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
