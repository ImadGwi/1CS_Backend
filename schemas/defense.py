from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import datetime
from models.Defense import JuryType
from schemas.management import ManagementResponse

class JuryItem(BaseModel):
    type: JuryType
    ID: int

class DefenseBase(BaseModel):
    managementId: int
    defeanseHead: Optional[int] = Field(default=None)
    defeanseJury: Optional[List[JuryItem]] = Field(default=None)
    finalGrade: Optional[float] = Field(default=None)
    startDefenseDate: Optional[datetime] = Field(default=None)
    endDefenseDate: Optional[datetime] = Field(default=None)
    defenseLocation: Optional[int] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)

class DefenseCreate(DefenseBase):
    pass

class DefenseUpdate(BaseModel):
    defeanseHead: Optional[int] = Field(default=None)
    defeanseJury: Optional[List[JuryItem]] = Field(default=None)
    finalGrade: Optional[float] = Field(default=None)
    startDefenseDate: Optional[datetime] = Field(default=None)
    endDefenseDate: Optional[datetime] = Field(default=None)
    defenseLocation: Optional[int] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)

class DefenseResponse(DefenseBase):
    id: int
    createdAt: datetime
    updatedAt: datetime

    model_config = ConfigDict(from_attributes=True)

class DefenseFullJoin(DefenseResponse):
    management: Optional[ManagementResponse] = None
    
