from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint
from datetime import datetime
from typing import List, TYPE_CHECKING
from enum import Enum

# --- ENCRYPTION TEST BLOCK START ---
# To remove: delete this block and uncomment the original `content` line below.
from sqlalchemy import TypeDecorator
from cryptography.fernet import Fernet
from core.config import settings

# A randomly generated test key. DO NOT USE IN PRODUCTION.
TEST_ENCRYPTION_KEY = Fernet.generate_key() 
fernet = Fernet(settings.MSG_ENCRYPT_KEY.get_secret_value())

class EncryptedText(TypeDecorator):
    impl = String(1000)

    def process_bind_param(self, value, dialect):
        if value is None: return value
        return fernet.encrypt(value.encode()).decode()

    def process_result_value(self, value, dialect):
        if value is None: return value
        return fernet.decrypt(value.encode()).decode()
# --- ENCRYPTION TEST BLOCK END ---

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
    # content: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    content: Mapped[str | None] = mapped_column(EncryptedText, nullable=True) # ENCRYPTED LINE

    # Cloudinary URL — for IMAGE or PDF type
    fileUrl: Mapped[str | None] = mapped_column(String(500), nullable=True)

    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # relationships
    sender: Mapped["User"] = relationship("User", foreign_keys=[senderId])
    group: Mapped["Group"] = relationship("Group", foreign_keys=[groupId])
    reads: Mapped[List["MessageRead"]] = relationship("MessageRead", back_populates="message", cascade="all, delete-orphan")