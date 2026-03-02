from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, Boolean, DateTime , Float , ForeignKey , CheckConstraint , Date 
from datetime import datetime , date
from typing import List, TYPE_CHECKING
from enum import Enum

if TYPE_CHECKING:
    from models.Users import Student
    from models.Group import Group


class JoinReqStatus(str , Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"

class JoinReqType(str , Enum):
    JOIN = "join"
    INVITE = "invite"

class JoinReq(Base):
    __tablename__ = "join_reqs"
    id: Mapped[int] = mapped_column(primary_key=True , index=True , autoincrement=True)
    groupId: Mapped[int] = mapped_column(Integer, ForeignKey("groups.id"))
    studentId: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
   
    message: Mapped[str] = mapped_column(String(255) , default=None)
   
    status: Mapped[JoinReqStatus] = mapped_column(String(20), default=JoinReqStatus.PENDING)
    reqType : Mapped[JoinReqType] = mapped_column(String(20) )
   
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    

    student: Mapped["Student"] = relationship("Student", back_populates="join_reqs")
    group: Mapped["Group"] = relationship("Group",
     back_populates="join_reqs" , 
     cascade="all, delete"
     )  