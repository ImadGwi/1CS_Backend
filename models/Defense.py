from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey , JSON , Enum as SAEnum
from sqlalchemy.ext.mutable import MutableList

from datetime import datetime , date
from typing import List, TYPE_CHECKING, Dict, Any
from enum import Enum
from sqlalchemy.orm import validates

if TYPE_CHECKING:
    from models.Users import Student
    from models.JoinReq import JoinReq
    from models.Management import Management

class JuryType(str, Enum):
    HEAD = "head"
    EXAMINER = "examiner"
    OTHER = "other"

class DefenseStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
class Defense(Base):
    __tablename__ = "defenses"
    id: Mapped[int] = mapped_column(primary_key=True , index=True , autoincrement=True)
    managementId: Mapped[int] = mapped_column(Integer, ForeignKey("managements.id"))
    status : Mapped[DefenseStatus] = mapped_column(SAEnum(DefenseStatus), nullable=True , default=DefenseStatus.PENDING)

    reason : Mapped[str | None] = mapped_column(String(100), nullable=True)

    defeanseHead : Mapped[int | None] = mapped_column(Integer , ForeignKey("teachers.id") , nullable=True)
    defeanseJury : Mapped[list[Dict[str, Any]] | None] = mapped_column(MutableList.as_mutable(JSON) , nullable=True)

    resume: Mapped[str] = mapped_column(String(500))
    justification: Mapped[str] = mapped_column(String(500))
    challenges: Mapped[str | None] = mapped_column(String(500), nullable=True)


    masterGrade: Mapped[float | None] = mapped_column(Float, nullable=True)
    engineerGrade: Mapped[float | None] = mapped_column(Float, nullable=True)
    
    startDefenseDate: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    endDefenseDate: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    defenseLocation: Mapped[int | None] = mapped_column(Integer, ForeignKey("rooms.id"), nullable=True)
    

    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now )

    #relationships
    management: Mapped["Management"] = relationship("Management", foreign_keys=[managementId])
    room: Mapped["Room"] = relationship("Room", foreign_keys=[defenseLocation])
    
    @validates("defeanseJury")
    def validate_defeanseJury(self, key, value):
        if value is None:
            return value
            
        if not isinstance(value, list):
            raise ValueError("defeanseJury must be a list of objects")
            
        valid_types = [e.value for e in JuryType]
        
        for item in value:
            if not isinstance(item, dict):
                raise ValueError("Each element in defeanseJury must be an object (dictionary)")
                
            if "type" not in item or "ID" not in item:
                raise ValueError("Each jury element must contain exactly 'type' and 'ID'")
                
            if item["type"] not in valid_types:
                raise ValueError(f"Jury type '{item['type']}' is invalid. Must be one of {valid_types}")
                
            if not isinstance(item["ID"], int):
                raise ValueError("Jury ID must be an integer")
                
        return value