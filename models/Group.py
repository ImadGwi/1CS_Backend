from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey 
from datetime import datetime , date
from typing import List, TYPE_CHECKING
from enum import Enum

if TYPE_CHECKING:
    from models.Users import Student
    from models.JoinReq import JoinReq
    from models.Management import Management
    from models.Annonce import Annonce


class Group(Base):
    __tablename__ = "groups"
    id: Mapped[int] = mapped_column(primary_key=True , index=True , autoincrement=True)
    title: Mapped[str] = mapped_column(String(60))
    leaderId: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    
    # topicId: Mapped[int] = mapped_column(Integer, ForeignKey("topics.id"))

    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now )


    #relationships

    students: Mapped[List["Student"]] = relationship("Student",
     back_populates="group" ,
     foreign_keys="Student.groupId"
    )
    join_reqs: Mapped[List["JoinReq"]] = relationship("JoinReq", back_populates="group")
    hopes: Mapped[List["Hope"]] = relationship("Hope", back_populates="group")
    #1-1
    managements: Mapped["Management"] = relationship("Management", back_populates="group")
    # annonces: Mapped[List["Annonce"]] = relationship("Annonce", back_populates="group")