from typing import TYPE_CHECKING
from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime  , ForeignKey , Date
from datetime import datetime , date 
from enum import Enum
from sqlalchemy.sql import func


class SessionTypes(str , Enum):
    TOPIC_SUBMISSION = "topic_submission"
    TEAM_FORMATION = "team_formation"
    TOPIC_SELECTION= "topic_selection"
    PROJECT_REALISATION = "project_realisation"
    
    

class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True , autoincrement=True , index=True)
    sessionType : Mapped[SessionTypes] =mapped_column(String(30) , unique=True)
    #TODO: make type as unique with no allwoing null 
    startDate: Mapped[date] = mapped_column(Date, default=date.today())
    endDate: Mapped[Date] = mapped_column(Date)
    year_id : Mapped[int] = mapped_column(Integer , ForeignKey("years.id"))

