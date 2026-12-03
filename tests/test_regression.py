"""Регрессионные и модульные тесты после отладки (День 6)."""
import os
import unittest
from src.services.application import HelpDeskApplication


class TestHelpDeskRegression(unittest.TestCase):
    def setUp(self) -> None:
        self.app = HelpDeskApplication()
        self.app.seed_initial_data()

    def test_01_whitespace_fields_rejected(self) -> None:
        u = self.app.auth_service.login("ivanov@company.ru", "pass1234")
        with self.assertRaises(ValueError):
            self.app.ticket_service.create_ticket(u.user_id, "     ", "Описание проблемы", "Сеть и VPN")

    def test_02_non_string_login_handled(self) -> None:
        with self.assertRaises(ValueError):
            self.app.auth_service.login(None, "pass1234")  # type: ignore

    def test_03_invalid_category_rejected(self) -> None:
        u = self.app.auth_service.login("ivanov@company.ru", "pass1234")
        with self.assertRaises(ValueError):
            self.app.ticket_service.create_ticket(u.user_id, "Сбой принтера", "Не печатает", "НесуществующаяКатегория")

    def test_04_whitespace_password_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.app.user_service.create_user("Тест Тестов", "test@company.ru", "      ")

    def test_05_log_file_created_without_passwords(self) -> None:
        fresh_app = HelpDeskApplication()
        fresh_app.run_integrated_workflow()
        self.assertTrue(os.path.exists("application.log"))
        with open("application.log", "r", encoding="utf-8") as lf:
            content = lf.read()
        self.assertIn("INFO", content)
        self.assertIn("WARNING", content)
        self.assertNotIn("pass1234", content)
        self.assertNotIn("wrong_pass", content)


if __name__ == "__main__":
    unittest.main(verbosity=2)
