from typing import TYPE_CHECKING
from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey , Boolean , Text
from datetime import datetime , date , timedelta,timezone 
from enum import Enum
from sqlalchemy.sql import func


class SessionTypes(str , Enum):
    TOPIC_SUBMISSION = "topic_submission"
    PROJECT_REALISATION = "project_realisation"
    TEAM_FORMATION = "team_formation"
    TOPIC_SELECTION= "topic_selection"

class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True , autoincrement=True , index=True)
    sessionType : Mapped[SessionTypes] =mapped_column(String(30))
    
    startDate: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    endDate: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    year_id : Mapped[int] = mapped_column(Integer , ForeignKey("years.id"))

