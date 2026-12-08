"""Модуль управления заявками технической поддержки (TicketService)."""
from typing import Dict, List, Optional
from config.settings import (
    ALLOWED_PRIORITIES,
    ALLOWED_STATUSES,
    MAX_ATTACHMENT_MB,
    VALID_TRANSITIONS,
)
from src.exceptions import BusinessRuleError, NotFoundError, ValidationError
from src.models.entities import Attachment, Comment, Ticket
from src.modules.users.user_service import UserService
from src.utils.logger import setup_logger
from src.utils.validators import validate_positive_int, validate_string_length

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
        clean_title = validate_string_length(title, "Тема заявки", min_len=4, max_len=120)
        clean_desc = validate_string_length(description, "Описание проблемы", min_len=5, max_len=2000)
        clean_cat = validate_string_length(category, "Категория", min_len=2, max_len=60)

        valid_cats = {c.name for c in self._user_service.list_categories()}
        if clean_cat not in valid_cats:
            logger.warning(f"Указана несуществующая категория '{clean_cat}' при создании заявки")
            raise ValidationError(
                f"Категория '{clean_cat}' отсутствует в справочнике системы.",
                field="category",
            )

        if priority not in ALLOWED_PRIORITIES:
            logger.warning(f"Указан недопустимый приоритет '{priority}' при создании заявки")
            raise ValidationError(
                f"Недопустимый приоритет '{priority}'. Допустимые значения: {', '.join(ALLOWED_PRIORITIES)}.",
                field="priority",
            )

        ticket = Ticket(
            ticket_id=self._next_ticket_id,
            title=clean_title,
            description=clean_desc,
            category=clean_cat,
            priority=priority,
            author_id=author.user_id,
        )
        self._tickets[self._next_ticket_id] = ticket
        self._next_ticket_id += 1
        logger.info(f"Создана заявка #{ticket.ticket_id} (автор ID={author.user_id}, приоритет={priority})")
        return ticket

    def attach_file(self, ticket_id: int, file_name: str, file_size_kb: int) -> Attachment:
        ticket = self.get_ticket(ticket_id)
        clean_name = validate_string_length(file_name, "Имя файла", min_len=3, max_len=150)
        valid_size = validate_positive_int(
            file_size_kb,
            "Размер вложения (КБ)",
            min_val=1,
            max_val=MAX_ATTACHMENT_MB * 1024,
        )
        att = Attachment(
            attachment_id=self._next_attachment_id,
            file_name=clean_name,
            file_size_kb=valid_size,
        )
        ticket.attachments.append(att)
        self._next_attachment_id += 1
        logger.debug(f"К заявке #{ticket_id} прикреплён файл '{clean_name}' ({valid_size} КБ)")
        return att

    def assign_engineer(self, ticket_id: int, engineer_id: int, priority: Optional[str] = None) -> Ticket:
        ticket = self.get_ticket(ticket_id)
        engineer = self._user_service.get_by_id(engineer_id)
        if engineer.role != "Специалист ТП":
            logger.warning(f"Попытка назначить пользователя ID={engineer_id} (роль={engineer.role}) на заявку #{ticket_id}")
            raise BusinessRuleError("Назначить исполнителем можно только пользователя с ролью 'Специалист ТП'.")
        if priority is not None:
            if priority not in ALLOWED_PRIORITIES:
                raise ValidationError(f"Недопустимый приоритет: '{priority}'.", field="priority")
            ticket.priority = priority
        ticket.assignee_id = engineer.user_id
        if ticket.status == "Новая":
            self.change_status(ticket_id, "В работе")
        logger.info(f"На заявку #{ticket_id} назначен специалист ID={engineer.user_id}")
        return ticket

    def change_status(self, ticket_id: int, new_status: str) -> Ticket:
        if new_status not in ALLOWED_STATUSES:
            raise ValidationError(f"Недопустимый статус заявки: '{new_status}'.", field="status")
        ticket = self.get_ticket(ticket_id)
        allowed_next = VALID_TRANSITIONS.get(ticket.status, ())
        if new_status not in allowed_next:
            logger.warning(
                f"Нарушение бизнес-правила перехода статуса заявки #{ticket_id}: '{ticket.status}' -> '{new_status}'"
            )
            raise BusinessRuleError(
                f"Недопустимый переход статуса заявки #{ticket_id}: '{ticket.status}' -> '{new_status}'."
            )
        old_status = ticket.status
        ticket.status = new_status
        logger.info(f"Статус заявки #{ticket_id} изменён: '{old_status}' -> '{new_status}'")
        return ticket

    def add_comment(self, ticket_id: int, author_id: int, text: str) -> Comment:
        ticket = self.get_ticket(ticket_id)
        author = self._user_service.get_by_id(author_id)
        clean_text = validate_string_length(text, "Текст комментария", min_len=2, max_len=1000)
        comment = Comment(
            comment_id=self._next_comment_id,
            author_id=author.user_id,
            author_name=author.full_name,
            text=clean_text,
        )
        ticket.comments.append(comment)
        self._next_comment_id += 1
        logger.debug(f"Добавлен комментарий #{comment.comment_id} к заявке #{ticket_id}")
        return comment

    def get_ticket(self, ticket_id: int) -> Ticket:
        valid_id = validate_positive_int(ticket_id, "ID заявки", min_val=1, max_val=1_000_000_000)
        ticket = self._tickets.get(valid_id)
        if not ticket:
            logger.warning(f"Заявка #{valid_id} не найдена")
            raise NotFoundError(f"Заявка #{valid_id} не найдена.", entity="Ticket")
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
