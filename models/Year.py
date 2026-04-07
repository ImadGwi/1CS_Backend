from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey , Boolean , Text,Date
from datetime import datetime , date
from typing import List


#to implement Later 
#if need any attribute of configuration add it then at the end make migration 

class Year(Base):
    __tablename__= "years"

    id: Mapped[int] = mapped_column(Integer , primary_key=True , index=True , autoincrement=True)
    startDate: Mapped[date] = mapped_column(Date, default=date.today())
    endDate: Mapped[date] = mapped_column(Date , default=date.today())
    maxGroupNumber: Mapped[int] = mapped_column(Integer , default= 1 )
    isStartUpAllowed: Mapped[bool] = mapped_column(Boolean , default=False)
    maxStartUpNumber :  Mapped[int | None] = mapped_column(Integer , nullable=True)
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now )

    

    #relationships
    specialties: Mapped[List["Specialty"]] = relationship("Specialty", back_populates="year")