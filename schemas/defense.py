from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import datetime
from models.Defense import JuryType, DefenseStatus
from schemas.management import ManagementResponse
from schemas.room import RoomResponse

class JuryItem(BaseModel):
    type: JuryType
    ID: int

class DefenseBase(BaseModel):
    managementId: int
    defeanseHead: Optional[int] = Field(default=None)
    defeanseJury: Optional[List[JuryItem]] = Field(default=None)
    masterGrade: Optional[float] = Field(default=None)
    engineerGrade: Optional[float] = Field(default=None)
    startDefenseDate: Optional[datetime] = Field(default=None)
    endDefenseDate: Optional[datetime] = Field(default=None)
    defenseLocation: Optional[int] = Field(default=None)
    reason: Optional[str] = Field(default=None)
    status: Optional[DefenseStatus] = Field(default=None)
    resume: str
    justification: str
    challenges: Optional[str] = Field(default=None)
    model_config = ConfigDict(from_attributes=True)

class DefenseCreate(BaseModel):
    managementId: int
    resume: str
    justification: str
    challenges: Optional[str] = Field(default=None)
    model_config = ConfigDict(from_attributes=True)


class DefenseUpdate(BaseModel):
    defeanseHead: Optional[int] = Field(default=None)
    defeanseJury: Optional[List[JuryItem]] = Field(default=None)
    masterGrade: Optional[float] = Field(default=None)
    engineerGrade: Optional[float] = Field(default=None)
    startDefenseDate: Optional[datetime] = Field(default=None)
    endDefenseDate: Optional[datetime] = Field(default=None)
    defenseLocation: Optional[int] = Field(default=None)
    reason: Optional[str] = Field(default=None)
    status: Optional[DefenseStatus] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)

class DefenseResponse(DefenseBase):
    id: int
    createdAt: datetime
    updatedAt: datetime

    model_config = ConfigDict(from_attributes=True)

class DefenseFullJoin(DefenseResponse):
    management: Optional[ManagementResponse] = None
    room: Optional[RoomResponse] = None
    
class DefenseDecision(BaseModel):
    status: DefenseStatus
    reason: Optional[str] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)