"""Модуль управления заявками технической поддержки (TicketService)."""
from typing import Dict, List, Optional
from config.settings import (
    ALLOWED_PRIORITIES,
    ALLOWED_STATUSES,
    MAX_ATTACHMENT_MB,
    VALID_TRANSITIONS,
)
from src.models.entities import Attachment, Comment, Ticket
from src.modules.users.user_service import UserService
from src.utils.logger import setup_logger
from src.utils.validators import validate_non_empty

logger = setup_logger("HelpDesk.Tickets")


class TicketService:
    """Сервис жизненного цикла заявок, маршрутизации, комментариев и вложений."""

    def __init__(self, user_service: UserService) -> None:
        self._user_service = user_service
        self._tickets: Dict[int, Ticket] = {}
        self._next_ticket_id: int = 1001
        self._next_comment_id: int = 1
        self._next_attachment_id: int = 1

    def create_ticket(
        self,
        author_id: int,
        title: str,
        description: str,
        category: str,
        priority: str = "Средний",
    ) -> Ticket:
        author = self._user_service.get_by_id(author_id)
        if not author:
            logger.error(f"Попытка создать заявку от несуществующего author_id={author_id}")
            raise KeyError(f"Инициатор с ID={author_id} не найден.")

        clean_title = validate_non_empty(title, "Тема заявки", min_len=4)
        clean_desc = validate_non_empty(description, "Описание проблемы", min_len=5)
        clean_cat = validate_non_empty(category, "Категория", min_len=2)

        valid_cats = {c.name for c in self._user_service.list_categories()}
        if clean_cat not in valid_cats:
            logger.warning(f"Указана несуществующая категория '{clean_cat}' при создании заявки")
            raise ValueError(f"Категория '{clean_cat}' отсутствует в справочнике системы.")

        if priority not in ALLOWED_PRIORITIES:
            logger.warning(f"Указан недопустимый приоритет '{priority}'")
            raise ValueError(f"Недопустимый приоритет: {priority}")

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
        logger.info(f"Создана заявка #{ticket.ticket_id} (автор ID={author_id}, приоритет={priority})")
        return ticket

    def attach_file(self, ticket_id: int, file_name: str, file_size_kb: int) -> Attachment:
        ticket = self.get_ticket(ticket_id)
        clean_name = validate_non_empty(file_name, "Имя файла", min_len=3)
        if not isinstance(file_size_kb, int) or file_size_kb <= 0 or file_size_kb > MAX_ATTACHMENT_MB * 1024:
            logger.warning(f"Отклонён файл '{clean_name}' размером {file_size_kb} КБ для заявки #{ticket_id}")
            raise ValueError(f"Размер файла должен быть от 1 КБ до {MAX_ATTACHMENT_MB} МБ.")
        att = Attachment(
            attachment_id=self._next_attachment_id,
            file_name=clean_name,
            file_size_kb=file_size_kb,
        )
        ticket.attachments.append(att)
        self._next_attachment_id += 1
        logger.debug(f"К заявке #{ticket_id} прикреплён файл '{clean_name}' ({file_size_kb} КБ)")
        return att

    def assign_engineer(self, ticket_id: int, engineer_id: int, priority: Optional[str] = None) -> Ticket:
        ticket = self.get_ticket(ticket_id)
        engineer = self._user_service.get_by_id(engineer_id)
        if not engineer or engineer.role != "Специалист ТП":
            logger.warning(f"Попытка назначить некорректного исполнителя ID={engineer_id} на заявку #{ticket_id}")
            raise ValueError("Назначить можно только пользователя с ролью 'Специалист ТП'.")
        if priority:
            if priority not in ALLOWED_PRIORITIES:
                raise ValueError(f"Недопустимый приоритет: {priority}")
            ticket.priority = priority
        ticket.assignee_id = engineer_id
        if ticket.status == "Новая":
            self.change_status(ticket_id, "В работе")
        logger.info(f"На заявку #{ticket_id} назначен специалист ID={engineer_id}")
        return ticket

    def change_status(self, ticket_id: int, new_status: str) -> Ticket:
        if new_status not in ALLOWED_STATUSES:
            raise ValueError(f"Недопустимый статус заявки: {new_status}")
        ticket = self.get_ticket(ticket_id)
        allowed_next = VALID_TRANSITIONS.get(ticket.status, ())
        if new_status not in allowed_next:
            logger.warning(
                f"Заблокирован недопустимый переход заявки #{ticket_id}: '{ticket.status}' -> '{new_status}'"
            )
            raise ValueError(
                f"Некорректный переход статуса: '{ticket.status}' -> '{new_status}'."
            )
        old_status = ticket.status
        ticket.status = new_status
        logger.info(f"Статус заявки #{ticket_id} изменён: '{old_status}' -> '{new_status}'")
        return ticket

    def add_comment(self, ticket_id: int, author_id: int, text: str) -> Comment:
        ticket = self.get_ticket(ticket_id)
        author = self._user_service.get_by_id(author_id)
        if not author:
            raise KeyError(f"Пользователь с ID={author_id} не найден.")
        clean_text = validate_non_empty(text, "Комментарий", min_len=2)
        comment = Comment(
            comment_id=self._next_comment_id,
            author_id=author_id,
            author_name=author.full_name,
            text=clean_text,
        )
        ticket.comments.append(comment)
        self._next_comment_id += 1
        logger.debug(f"Добавлен комментарий #{comment.comment_id} к заявке #{ticket_id}")
        return comment

    def get_ticket(self, ticket_id: int) -> Ticket:
        ticket = self._tickets.get(ticket_id)
        if not ticket:
            logger.error(f"Запрошена несуществующая заявка #{ticket_id}")
            raise KeyError(f"Заявка #{ticket_id} не найдена.")
        return ticket

    def search_tickets(
        self,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        keyword: Optional[str] = None,
        author_id: Optional[int] = None,
    ) -> List[Ticket]:
        result = list(self._tickets.values())
        if status:
            result = [t for t in result if t.status == status]
        if priority:
            result = [t for t in result if t.priority == priority]
        if author_id is not None:
            result = [t for t in result if t.author_id == author_id]
        if keyword:
            kw = keyword.strip().lower()
            result = [t for t in result if kw in t.title.lower() or kw in t.description.lower()]
        return result
