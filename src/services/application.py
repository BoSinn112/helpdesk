"""Интеграционный слой приложения HelpDesk (связывание модулей в единую систему)."""
from config.settings import APP_NAME, APP_VERSION
from src.components.console_view import render_dashboard, render_ticket_card, render_ticket_table
from src.modules.authentication.auth_service import AuthService
from src.modules.tickets.ticket_service import TicketService
from src.modules.users.user_service import UserService
from src.services.report_service import ReportService


class HelpDeskApplication:
    """Единый контроллер-фасад, объединяющий модули пользователей, авторизации, заявок и аналитики."""

    def __init__(self) -> None:
        self.app_name = APP_NAME
        self.version = APP_VERSION
        self.user_service = UserService()
        self.auth_service = AuthService(self.user_service)
        self.ticket_service = TicketService(self.user_service)
        self.report_service = ReportService(self.ticket_service, self.user_service)

    def seed_initial_data(self) -> None:
        """Инициализирует базовые учётные записи ролей системы."""
        self.user_service.create_user("Иванов Иван", "ivanov@company.ru", "pass1234", "Инициатор")
        self.user_service.create_user("Петров Алексей", "petrov@company.ru", "eng1234", "Специалист ТП")
        self.user_service.create_user("Соколова Мария", "sokolova@company.ru", "disp123", "Диспетчер")
        self.user_service.create_user("Админов Сергей", "admin@company.ru", "admin12", "Администратор")

    def run_integrated_workflow(self) -> None:
        """Выполняет сквозной интеграционный сценарий работы всех модулей системы."""
        print(f"=== Запуск {self.app_name} v{self.version} ===")
        self.seed_initial_data()
        print(f"[1. Инициализация] Загружено пользователей: {len(self.user_service.list_users())}")

        # Сценарий 1: Авторизация Инициатора и создание заявки с вложением
        user = self.auth_service.login("ivanov@company.ru", "pass1234")
        print(f"[2. Авторизация] Вход выполнен: {user.full_name} ({user.role})")

        ticket = self.ticket_service.create_ticket(
            author_id=user.user_id,
            title="Не работает доступ к корпоративному VPN",
            description="При подключении возникает ошибка TLS-рукопожатия.",
            category="Сеть и VPN",
            priority="Высокий",
        )
        self.ticket_service.attach_file(ticket.ticket_id, "vpn_error.png", 420)
        print(f"[3. Создание заявки] Зарегистрирована заявка #{ticket.ticket_id} | Статус: {ticket.status}")
        self.auth_service.logout()

        # Сценарий 2: Вход Диспетчера и назначение исполнителя
        disp = self.auth_service.login("sokolova@company.ru", "disp123")
        self.auth_service.require_role(("Диспетчер", "Администратор"))
        engineer = self.user_service.get_by_email("petrov@company.ru")
        self.ticket_service.assign_engineer(ticket.ticket_id, engineer.user_id, priority="Критический")
        print(f"[4. Маршрутизация] Диспетчер {disp.full_name} назначил инженера {engineer.full_name} -> Статус: {ticket.status}")
        self.auth_service.logout()

        # Сценарий 3: Работа инженера и подтверждение закрытия инициатором
        eng = self.auth_service.login("petrov@company.ru", "eng1234")
        self.ticket_service.add_comment(ticket.ticket_id, eng.user_id, "Сертификат VPN обновлён, доступ восстановлен.")
        self.ticket_service.change_status(ticket.ticket_id, "Выполнена")
        self.auth_service.logout()

        self.auth_service.login("ivanov@company.ru", "pass1234")
        self.ticket_service.change_status(ticket.ticket_id, "Закрыта")
        print(f"[5. Завершение] Инициатор подтвердил решение -> Итоговый статус: {ticket.status}")
        self.auth_service.logout()

        # Вывод карточки, реестра и аналитики
        print("\n" + render_ticket_card(ticket))
        print("\n" + render_ticket_table(self.ticket_service.search_tickets()))
        print("\n" + render_dashboard(self.report_service.get_dashboard_summary()))
        print("=== Работа приложения корректно завершена ===")
