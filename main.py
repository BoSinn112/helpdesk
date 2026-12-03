"""Точка входа и демонстрация работы модулей системы HelpDesk."""
from src.modules.authentication.auth_service import AuthService
from src.modules.tickets.ticket_service import TicketService
from src.modules.users.user_service import UserService


def run_demo() -> None:
    print("=== Запуск системы HelpDesk Support System ===")
    user_service = UserService()
    auth_service = AuthService(user_service)
    ticket_service = TicketService(user_service)

    # 1. Создание пользователей (UserService)
    initiator = user_service.create_user("Иванов Иван", "ivanov@company.ru", "pass1234", "Инициатор")
    engineer = user_service.create_user("Петров Алексей", "petrov@company.ru", "eng1234", "Специалист ТП")
    print(f"[OK] Созданы пользователи: {initiator.full_name} ({initiator.role}), {engineer.full_name} ({engineer.role})")

    # 2. Авторизация (AuthService)
    logged_user = auth_service.login("ivanov@company.ru", "pass1234")
    print(f"[OK] Успешный вход: {logged_user.full_name} | Роль: {logged_user.role}")

    # 3. Создание и обработка заявки (TicketService)
    ticket = ticket_service.create_ticket(
        author_id=logged_user.user_id,
        title="Не печатает сетевой принтер",
        description="В кабинете 304 принтер HP выдаёт ошибку подключения.",
        category="Оргтехника",
        priority="Высокий",
    )
    print(f"[OK] Создана заявка #{ticket.ticket_id}: '{ticket.title}' | Статус: {ticket.status}")

    ticket_service.assign_engineer(ticket.ticket_id, engineer.user_id)
    print(f"[OK] Назначен инженер ID={ticket.assignee_id} | Новый статус: {ticket.status}")

    ticket_service.add_comment(ticket.ticket_id, engineer.user_id, "Перезапущен спулер печати, драйвер обновлён.")
    ticket_service.change_status(ticket.ticket_id, "Выполнена")
    ticket_service.change_status(ticket.ticket_id, "Закрыта")
    print(f"[OK] Заявка #{ticket.ticket_id} завершена | Итоговый статус: {ticket.status} | Комментариев: {len(ticket.comments)}")


if __name__ == "__main__":
    run_demo()
