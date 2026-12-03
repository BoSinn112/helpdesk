"""Модели данных предметной области HelpDesk (соответствуют Class Diagram)."""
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
class Category:
    category_id: int
    name: str
    sla_hours: int = 24
    is_active: bool = True


@dataclass
class Comment:
    comment_id: int
    author_id: int
    author_name: str
    text: str
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))


@dataclass
class Attachment:
    attachment_id: int
    file_name: str
    file_size_kb: int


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
    attachments: List[Attachment] = field(default_factory=list)
