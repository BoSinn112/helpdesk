"""Модуль управления заявками технической поддержки (Ticket Management)."""
from typing import Dict, List, Optional
from config.settings import ALLOWED_PRIORITIES, ALLOWED_STATUSES
from src.models.entities import Comment, Ticket
from src.modules.users.user_service import UserService
from src.utils.validators import validate_non_empty


class TicketService:
    """Сервис создания, назначения, смены статусов и комментирования заявок."""

    def __init__(self, user_service: UserService) -> None:
        self._user_service = user_service
        self._tickets: Dict[int, Ticket] = {}
        self._next_ticket_id: int = 1001
        self._next_comment_id: int = 1

    def create_ticket(self, author_id: int, title: str, description: str, category: str, priority: str = "Средний") -> Ticket:
        author = self._user_service.get_by_id(author_id)
        if not author:
            raise KeyError(f"Инициатор с ID={author_id} не найден.")

        clean_title = validate_non_empty(title, "Тема заявки", min_len=4)
        clean_desc = validate_non_empty(description, "Описание проблемы", min_len=5)
        clean_cat = validate_non_empty(category, "Категория", min_len=2)

        if priority not in ALLOWED_PRIORITIES:
            raise ValueError(f"Некорректный приоритет: {priority}")

        ticket = Ticket(
            ticket_id=self._next_ticket_id,
            title=clean_title,
            description=clean_desc,
            category=clean_cat,
            priority=priority,
            author_id=author_id,
        )
        self._tickets[self._next_ticket_id] = ticket
        self._next_ticket_id += 1
        return ticket

    def assign_engineer(self, ticket_id: int, engineer_id: int) -> Ticket:
        ticket = self.get_ticket(ticket_id)
        engineer = self._user_service.get_by_id(engineer_id)
        if not engineer or engineer.role != "Специалист ТП":
            raise ValueError("Назначить можно только пользователя с ролью 'Специалист ТП'.")
        ticket.assignee_id = engineer_id
        ticket.status = "В работе"
        return ticket

    def change_status(self, ticket_id: int, new_status: str) -> Ticket:
        if new_status not in ALLOWED_STATUSES:
            raise ValueError(f"Недопустимый статус заявки: {new_status}")
        ticket = self.get_ticket(ticket_id)
        ticket.status = new_status
        return ticket

    def add_comment(self, ticket_id: int, author_id: int, text: str) -> Comment:
        ticket = self.get_ticket(ticket_id)
        author = self._user_service.get_by_id(author_id)
        if not author:
            raise KeyError(f"Пользователь с ID={author_id} не найден.")
        clean_text = validate_non_empty(text, "Комментарий", min_len=2)

        comment = Comment(
            comment_id=self._next_comment_id,
            author_name=author.full_name,
            text=clean_text,
        )
        ticket.comments.append(comment)
        self._next_comment_id += 1
        return comment

    def get_ticket(self, ticket_id: int) -> Ticket:
        ticket = self._tickets.get(ticket_id)
        if not ticket:
            raise KeyError(f"Заявка #{ticket_id} не найдена.")
        return ticket

    def filter_tickets(self, status: Optional[str] = None) -> List[Ticket]:
        if status:
            return [t for t in self._tickets.values() if t.status == status]
        return list(self._tickets.values())
