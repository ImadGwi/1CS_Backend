from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, DateTime, ForeignKey, UniqueConstraint
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.Message import Message
    from models.Users import User


class MessageRead(Base):
    __tablename__ = "message_reads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, index=True)

    messageId: Mapped[int] = mapped_column(Integer, ForeignKey("messages.id", ondelete="CASCADE"))
    userId: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"))

    readAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # relationships
    message: Mapped["Message"] = relationship("Message", back_populates="reads")
    user: Mapped["User"] = relationship("User", foreign_keys=[userId])

    __table_args__ = (
        UniqueConstraint("messageId", "userId", name="uq_message_read_user"),
    )
