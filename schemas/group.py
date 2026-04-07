from pydantic import BaseModel , ConfigDict
from schemas.user import UserPublic , StudentPublic
from typing import List , Optional , TYPE_CHECKING

from schemas.hope import HopeResponse

class GroupCreate(BaseModel):
    title: str | None = None

    model_config = ConfigDict(from_attributes=True)

    
    

class GroupResponse(BaseModel):
    id: int
    title: str
    leaderId: int
    students: List[StudentPublic]

    model_config = ConfigDict(from_attributes=True)

class GroupInfoResponse(BaseModel):
    id: int
    title: str
    leaderId: int
    
    model_config = ConfigDict(from_attributes=True)

class GroupWithHopeResponse(BaseModel):
    id: int
    title: str
    leaderId: int
    hopes: Optional[List[HopeResponse]] = None

    model_config = ConfigDict(from_attributes=True)
    
