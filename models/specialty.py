from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint
from datetime import datetime
from typing import List, TYPE_CHECKING
from enum import Enum

if TYPE_CHECKING:
    from models.Year import Year


class SpecialtyCode(str, Enum):
    CS = "CS"
    AI = "AI"
    ISI = "ISI"
    CEO = "CEO" 
    


class Specialty(Base):
    __tablename__ = "specialties"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[SpecialtyCode] = mapped_column(String(10), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    
    yearId: Mapped[int] = mapped_column(Integer,ForeignKey("years.id"), nullable=False)

    #relationships
    year: Mapped["Year"] = relationship("Year", back_populates="specialties" , foreign_keys=[yearId])
    

    #add unique constrainr for (yearId + code)
    __table_args__ = (UniqueConstraint('yearId', 'code', name='uq_specialty_year_code'),)