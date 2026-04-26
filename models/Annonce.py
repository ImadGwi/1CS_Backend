from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime  , ForeignKey , DateTime
from datetime import datetime 
from typing import TYPE_CHECKING



class Annonce(Base):
    __tablename__ = "annonces"
    id: Mapped[int] = mapped_column(Integer, primary_key=True , autoincrement=True , index=True)
    title: Mapped[str] = mapped_column(String(100) , unique=True)
    content: Mapped[str] = mapped_column(String(1000))
    senderId: Mapped[int] = mapped_column(Integer , ForeignKey("teachers.id"))
    groupId: Mapped[int] = mapped_column(Integer , ForeignKey("groups.id"))
    

    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now )

    #relationships with no back_populates
    sender: Mapped["Teacher"] = relationship()
    group: Mapped["Group"] = relationship()

    

