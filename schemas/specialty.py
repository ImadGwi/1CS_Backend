from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from models.specialty import SpecialtyCode

class SpecialtyBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    code: str = Field(..., min_length=2, max_length=10)
    description: str = Field(..., min_length=5, max_length=255)
    
    yearId: int

    model_config = ConfigDict(from_attributes=True)

class SpecialtyCreate(SpecialtyBase):
    pass

class SpecialtyUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    code: Optional[str] = Field(default=None)
    description: Optional[str] = Field(default=None, max_length=255)
    yearId: Optional[int] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)

class SpecialtyResponse(SpecialtyBase):
    id: int
    count: Optional[int] = None
    
class SpecialtyStatistic(BaseModel):
    specialtyId: Optional[int]
    studentCount: int

class SpecialtyStatisticResponse(BaseModel):
    studentCount: int
    categories: List[SpecialtyStatistic]
