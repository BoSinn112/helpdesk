"""Сервис сводной статистики и дашборда (ReportService)."""
from typing import Dict
from config.settings import ALLOWED_STATUSES
from src.modules.tickets.ticket_service import TicketService
from src.modules.users.user_service import UserService


class ReportService:
    """Аналитический сервис для формирования сводной статистики по заявкам и пользователям."""

    def __init__(self, ticket_service: TicketService, user_service: UserService) -> None:
        self._ticket_service = ticket_service
        self._user_service = user_service

    def get_dashboard_summary(self) -> Dict[str, object]:
        all_tickets = self._ticket_service.search_tickets()
        by_status = {st: 0 for st in ALLOWED_STATUSES}
        for t in all_tickets:
            by_status[t.status] = by_status.get(t.status, 0) + 1
        return {
            "total_users": len(self._user_service.list_users()),
            "total_tickets": len(all_tickets),
            "by_status": by_status,
        }
