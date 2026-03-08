from pydantic import BaseModel , Field , ConfigDict
from typing import Optional , List
from datetime import datetime , date
from enum import Enum
from models.Topic import TopicStatus , TopicCreateStatus
from schemas.user import UserPublic

class TopicBase(BaseModel):
    title: str = Field(..., min_length=3 , max_length=100)
    description: str = Field(..., min_length=10 , max_length=1000)
    isStartUp: bool = Field(default=False)
    docUrl : Optional[str] = Field(default=None)
    reservedGroup : Optional[int] = Field(default=None)
    maxGroupNumber: Optional[int] = Field(default=1)

    model_config = ConfigDict(from_attributes=True)

class TopicCreate(TopicBase):
    status : Optional[TopicCreateStatus] = Field(default=TopicStatus.PENDING)

class TopicUpdate(BaseModel):
    id : int
    title: Optional[str] = Field(default=None , min_length=3 , max_length=100)
    description: Optional[str] = Field(default=None , min_length=10 , max_length=1000)
    isStartUp: Optional[bool] = Field(default=None)
    docUrl : Optional[str] = Field(default=None)
    status : Optional[TopicStatus] = Field(default=None)
    reservedGroup : Optional[int] = Field(default=None)
    maxGroupNumber: Optional[int] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)

class TopicResponse(TopicBase):
    id: int
    createdBy: int
    owner: Optional[UserPublic] = Field(default=None)
    status : Optional[TopicStatus] = Field(default=TopicStatus.PENDING)

    # createdAt: datetime
    # updatedAt: datetime
    
class GetTopic(BaseModel):
    status: Optional[TopicStatus] = Field(default=None)
    createdBy: Optional[int] = Field(default=None)
    
    model_config = ConfigDict(from_attributes=True)

class DecisionTopic(BaseModel):
    id : int
    status : TopicStatus

    model_config = ConfigDict(from_attributes=True)


