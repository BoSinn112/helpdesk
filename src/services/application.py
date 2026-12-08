"""Интеграционный слой приложения HelpDesk с обработкой исключений и освобождением ресурсов."""
from typing import Optional
from config.settings import APP_NAME, APP_VERSION
from src.components.console_view import render_dashboard, render_ticket_card, render_ticket_table
from src.exceptions import ExternalServiceError, HelpDeskError
from src.models.entities import Ticket
from src.modules.authentication.auth_service import AuthService
from src.modules.tickets.ticket_service import TicketService
from src.modules.users.user_service import UserService
from src.services.report_service import ReportService
from src.utils.logger import setup_logger

logger = setup_logger("HelpDesk.App")


class HelpDeskApplication:
    """Единый контроллер-фасад, объединяющий модули системы и обработку исключений."""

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

    def export_snapshot(self, filepath: str) -> str:
        """Сохраняет текстовый снимок состояния системы с гарантированным закрытием дескриптора в finally."""
        fh = None
        try:
            fh = open(filepath, "w", encoding="utf-8")
            fh.write(render_dashboard(self.report_service.get_dashboard_summary()) + "\n")
            logger.info(f"Сформирован снимок состояния системы в файле '{filepath}'")
            return filepath
        except OSError as exc:
            logger.error(f"Ошибка записи снимка в файл '{filepath}': {exc}")
            raise ExternalServiceError("Не удалось сохранить файл отчёта из-за ошибки файловой системы.") from exc
        finally:
            if fh is not None and not fh.closed:
                fh.close()

    def safe_create_ticket(
        self,
        author_id: int,
        title: str,
        description: str,
        category: str,
        priority: str = "Средний",
    ) -> Optional[Ticket]:
        """Безопасное создание заявки с перехватом HelpDeskError и возвратом понятного сообщения."""
        try:
            return self.ticket_service.create_ticket(author_id, title, description, category, priority)
        except HelpDeskError as exc:
            logger.warning(f"Отклонено создание заявки [{exc.code}]: {exc}")
            print(f"[Ошибка] {exc.user_message}")
            return None
        except Exception as exc:
            logger.critical(f"Неожиданная ошибка при создании заявки: {exc}", exc_info=True)
            print("[Ошибка] Внутренняя ошибка сервиса заявок. Обратитесь к администратору.")
            return None

    def run_integrated_workflow(self) -> None:
        """Выполняет сквозной рабочий сценарий с демонстрацией штатной работы и обработки исключений."""
        logger.info(f"Запуск приложения {self.app_name} v{self.version}")
        self.seed_initial_data()

        try:
            user = self.auth_service.login("ivanov@company.ru", "pass1234")
            ticket = self.ticket_service.create_ticket(
                author_id=user.user_id,
                title="Не работает доступ к корпоративному VPN",
                description="При подключении возникает ошибка TLS-рукопожатия.",
                category="Сеть и VPN",
                priority="Высокий",
            )
            self.ticket_service.attach_file(ticket.ticket_id, "vpn_error.png", 420)
        finally:
            self.auth_service.logout()

        # Проверка обработки исключительных ситуаций
        for label, fn in (
            ("Неверный пароль", lambda: self.auth_service.login("ivanov@company.ru", "wrong_pass")),
            ("Пустая тема заявки", lambda: self.ticket_service.create_ticket(1, "   ", "Описание", "Сеть и VPN")),
            ("Несуществующая заявка", lambda: self.ticket_service.get_ticket(9999)),
        ):
            try:
                fn()
            except HelpDeskError as exc:
                print(f"[{label} -> {exc.code}] {exc.user_message}")

        try:
            self.auth_service.login("sokolova@company.ru", "disp123")
            engineer = self.user_service.get_by_id(2)
            self.ticket_service.assign_engineer(ticket.ticket_id, engineer.user_id, priority="Критический")
        finally:
            self.auth_service.logout()

        try:
            self.auth_service.login("petrov@company.ru", "eng1234")
            self.ticket_service.add_comment(ticket.ticket_id, engineer.user_id, "Сертификат VPN обновлён.")
            self.ticket_service.change_status(ticket.ticket_id, "Выполнена")
        finally:
            self.auth_service.logout()

        try:
            self.auth_service.login("ivanov@company.ru", "pass1234")
            self.ticket_service.change_status(ticket.ticket_id, "Закрыта")
        finally:
            self.auth_service.logout()

        print("\n" + render_ticket_card(ticket))
        print("\n" + render_ticket_table(self.ticket_service.search_tickets()))
        print("\n" + render_dashboard(self.report_service.get_dashboard_summary()))
        logger.info("Работа приложения корректно завершена")
