from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey , Boolean , Text,Date
from datetime import datetime , date


#to implement Later 
#if need any attribute of configuration add it then at the end make migration 

class Year(Base):
    __tablename__= "years"

    id: Mapped[int] = mapped_column(Integer , primary_key=True , index=True , autoincrement=True)
    startDate: Mapped[datetime] = mapped_column(Date , default=datetime.now)
    endDate: Mapped[datetime] = mapped_column(Date , default=datetime.now)
    maxGroupNumber: Mapped[int] = mapped_column(Integer , default= 1 )
    maxStartUpNumber :  Mapped[int] = mapped_column(Integer , default= 0 )
    isStartUpAllowed: Mapped[bool] = mapped_column(Boolean , default=False)
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now )

    

    