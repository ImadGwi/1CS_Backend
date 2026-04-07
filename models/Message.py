from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint
from datetime import datetime
from typing import List, TYPE_CHECKING
from enum import Enum

if TYPE_CHECKING:
    from models.Users import User
    from models.Group import Group
    from models.MessageRead import MessageRead


class MessageType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    PDF = "pdf"


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, index=True)

    groupId: Mapped[int] = mapped_column(Integer, ForeignKey("groups.id", ondelete="CASCADE"))
    senderId: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"))

    messageType: Mapped[MessageType] = mapped_column(String(10), default=MessageType.TEXT)

    # text content — only for TEXT type
    content: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    # Cloudinary URL — for IMAGE or PDF type
    fileUrl: Mapped[str | None] = mapped_column(String(500), nullable=True)

    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # relationships
    sender: Mapped["User"] = relationship("User", foreign_keys=[senderId])
    group: Mapped["Group"] = relationship("Group", foreign_keys=[groupId])
    reads: Mapped[List["MessageRead"]] = relationship("MessageRead", back_populates="message", cascade="all, delete-orphan")