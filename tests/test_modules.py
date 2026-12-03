"""Модульные тесты (unittest) для проверки корректности работы компонентов HelpDesk."""
import unittest
from src.modules.authentication.auth_service import AuthService
from src.modules.tickets.ticket_service import TicketService
from src.modules.users.user_service import UserService


class TestHelpDeskModules(unittest.TestCase):
    def setUp(self) -> None:
        self.users = UserService()
        self.auth = AuthService(self.users)
        self.tickets = TicketService(self.users)
        self.u1 = self.users.create_user("Сидоров Пётр", "sidorov@test.ru", "secret12", "Инициатор")
        self.eng = self.users.create_user("Смирнов Олег", "smirnov@test.ru", "secret12", "Специалист ТП")

    def test_01_login_success(self) -> None:
        user = self.auth.login("sidorov@test.ru", "secret12")
        self.assertEqual(user.email, "sidorov@test.ru")

    def test_02_login_wrong_password(self) -> None:
        with self.assertRaises(ValueError):
            self.auth.login("sidorov@test.ru", "wrongpass")

    def test_03_create_duplicate_user(self) -> None:
        with self.assertRaises(ValueError):
            self.users.create_user("Дубль", "sidorov@test.ru", "secret12")

    def test_04_ticket_lifecycle(self) -> None:
        t = self.tickets.create_ticket(self.u1.user_id, "Сбой VPN", "Не подключается клиент", "Сеть", "Высокий")
        self.assertEqual(t.status, "Новая")
        self.tickets.assign_engineer(t.ticket_id, self.eng.user_id)
        self.assertEqual(t.status, "В работе")
        self.tickets.change_status(t.ticket_id, "Закрыта")
        self.assertEqual(t.status, "Закрыта")

    def test_05_create_ticket_invalid_title(self) -> None:
        with self.assertRaises(ValueError):
            self.tickets.create_ticket(self.u1.user_id, "Ой", "Короткая тема", "ПО")


if __name__ == "__main__":
    unittest.main(verbosity=2)
