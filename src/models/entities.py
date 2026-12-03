"""Модели данных предметной области HelpDesk."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class User:
    user_id: int
    full_name: str
    email: str
    password_hash: str
    role: str = "Инициатор"
    is_active: bool = True


@dataclass
class Comment:
    comment_id: int
    author_name: str
    text: str
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))


@dataclass
class Ticket:
    ticket_id: int
    title: str
    description: str
    category: str
    priority: str
    author_id: int
    status: str = "Новая"
    assignee_id: Optional[int] = None
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))
    comments: List[Comment] = field(default_factory=list)
