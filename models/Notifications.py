from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, Boolean, DateTime , Float , ForeignKey , CheckConstraint , Date 
from datetime import datetime , date
from typing import List, TYPE_CHECKING
from enum import Enum

if TYPE_CHECKING :
    from models.Users import User


class NotificationType(str, Enum):
    KICK_OFF = "kick-off"
    TOPIC_ATTACHEMENT = "topic-attachement"
    DEFENSE_SLIDE = "defense-slide"
    INFO = "info"
    



class Notification(Base):
    __tablename__ = "notifications"
    id: Mapped[int] = mapped_column(primary_key=True , index=True , autoincrement=True)
    userId: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(60))
    message: Mapped[str] = mapped_column(String(255))
    isRead: Mapped[bool] = mapped_column(Boolean, default=False)
    type: Mapped[NotificationType] = mapped_column(String(30))
   
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now )

    #relationships
    user: Mapped["User"] = relationship("User", foreign_keys=[userId])