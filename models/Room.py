from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column 
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey 
from datetime import datetime , date 



class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(Integer , primary_key=True , autoincrement=True)
    name: Mapped[str] = mapped_column(String(50) , nullable=False)
    capacity: Mapped[int] = mapped_column(Integer , nullable=False)
    createdAt: Mapped[datetime] = mapped_column(DateTime , nullable=False , default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime , nullable=False , default=datetime.now)
    