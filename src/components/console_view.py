"""Компонент отображения данных интерфейса (уровень представления)."""
from typing import Dict, List
from src.models.entities import Ticket


def render_ticket_card(ticket: Ticket) -> str:
    """Форматирует подробную карточку заявки для вывода."""
    assignee = f"ID={ticket.assignee_id}" if ticket.assignee_id else "Не назначен"
    files = ", ".join(a.file_name for a in ticket.attachments) if ticket.attachments else "нет"
    return (
        f"--- Карточка заявки #{ticket.ticket_id} ---\n"
        f"Тема: {ticket.title} | Категория: {ticket.category} | Приоритет: {ticket.priority}\n"
        f"Статус: [{ticket.status}] | Исполнитель: {assignee} | Вложения: {files}\n"
        f"Комментариев: {len(ticket.comments)}"
    )


def render_ticket_table(tickets: List[Ticket]) -> str:
    """Форматирует список заявок в виде табличного реестра."""
    if not tickets:
        return "Заявки не найдены."
    lines = ["ID   | Статус       | Приоритет   | Тема", "-" * 58]
    for t in tickets:
        lines.append(f"{t.ticket_id:<4} | {t.status:<12} | {t.priority:<11} | {t.title}")
    return "\n".join(lines)


def render_dashboard(summary: Dict[str, object]) -> str:
    """Форматирует сводную статистику дашборда."""
    by_st = summary["by_status"]
    st_str = ", ".join(f"{k}: {v}" for k, v in by_st.items() if v > 0)
    return (
        f"=== Сводный дашборд HelpDesk ===\n"
        f"Всего пользователей: {summary['total_users']} | Всего заявок: {summary['total_tickets']}\n"
        f"Распределение по статусам: {st_str}"
    )
