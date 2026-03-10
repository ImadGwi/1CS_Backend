from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey , Boolean , Text
from datetime import datetime , date


#to implement Later 
#if need any attribute of configuration add it then at the end make migration 

class Year(Base):
    __tablename__= "years"

    id: Mapped[int] = mapped_column(Integer , primary_key=True , index=True)
    year: Mapped[int] = mapped_column(Integer , nullable=False , unique=True)

    maxGroupNumber: Mapped[int] = mapped_column(Integer ,  min=1)
    maxStartUpNumber :  Mapped[int] = mapped_column(Integer ,  min=1)

    isStartUpAllowed: Mapped[bool] = mapped_column(Boolean)

    
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now )

    

    