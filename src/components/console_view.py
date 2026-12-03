"""Компонент отображения данных заявок и пользователей (уровень представления)."""
from typing import List
from src.models.entities import Ticket


def render_ticket_summary(ticket: Ticket) -> str:
    """Форматирует карточку заявки для вывода пользователю."""
    assignee = f"ID={ticket.assignee_id}" if ticket.assignee_id else "Не назначен"
    return (
        f"Заявка #{ticket.ticket_id} | [{ticket.status}] | Приоритет: {ticket.priority}\n"
        f"Тема: {ticket.title} (Категория: {ticket.category})\n"
        f"Исполнитель: {assignee} | Комментариев: {len(ticket.comments)}"
    )


def render_ticket_list(tickets: List[Ticket]) -> str:
    """Форматирует реестр заявок в виде текстовой таблицы."""
    if not tickets:
        return "Список заявок пуст."
    lines = ["ID   | Статус       | Приоритет   | Тема", "-" * 55]
    for t in tickets:
        lines.append(f"{t.ticket_id:<4} | {t.status:<12} | {t.priority:<11} | {t.title}")
    return "\n".join(lines)
