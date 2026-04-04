from pydantic import BaseModel , ConfigDict
from schemas.user import UserPublic , StudentPublic
from typing import List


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