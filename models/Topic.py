from typing import List, TYPE_CHECKING
from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey , Boolean , Text
from datetime import datetime , date
from enum import Enum

if TYPE_CHECKING:
    from .TopicTag import TopicTag
    from .Teacher import Teacher

class TopicStatus(str , Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CLOSED = "closed" # when create a reserved topic for specify group
class TopicCreateStatus(str, Enum):
    PENDING = TopicStatus.PENDING.value
    CLOSED = TopicStatus.CLOSED.value
    
class Topic(Base):
    __tablename__ = "topics"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str] = mapped_column(Text)

    isStartUp: Mapped[bool] = mapped_column(Boolean, default=False)

    docUrl: Mapped[str | None] = mapped_column(String(255), nullable=True)    
    
    status :Mapped[TopicStatus] = mapped_column(default=TopicStatus.PENDING)
    reason : Mapped[str | None] = mapped_column(String(255), nullable=True)
    
    reservedGroup : Mapped[int | None] = mapped_column(Integer, ForeignKey("groups.id"), nullable=True)

    maxGroupNumber: Mapped[int] = mapped_column(Integer, default=1)
    actualGroupNumber: Mapped[int] = mapped_column(Integer, default=0)

    createdBy: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    decisionBy: Mapped[int | None] = mapped_column(Integer, ForeignKey("admins.id"), nullable=True)
    manager: Mapped[int | None] = mapped_column(Integer, ForeignKey("teachers.id"), nullable=True)
    coSupervisor: Mapped[int | None] = mapped_column(Integer, ForeignKey("teachers.id"), nullable=True)

    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


    #relationships
    owner: Mapped["User"] = relationship("User", back_populates="topics", foreign_keys=[createdBy])
    reserved_group: Mapped["Group"] = relationship("Group", foreign_keys=[reservedGroup])
    admin: Mapped["Admin"] = relationship("Admin", back_populates="topics", foreign_keys=[decisionBy])
    tags: Mapped[List["TopicTag"]] = relationship("TopicTag", back_populates="topic" , cascade="all, delete-orphan" , passive_deletes=True)

    

    

    