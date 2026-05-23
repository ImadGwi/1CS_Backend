from __future__ import annotations
from pydantic import BaseModel , Field , ConfigDict
from typing import Optional , List
from datetime import datetime , date
from enum import Enum
from models.Topic import TopicStatus , TopicCreateStatus
from schemas.user import UserPublic
from models.TopicTag import TagType



class TopicBase(BaseModel):
    title: str = Field(..., min_length=3 , max_length=100)
    description: str = Field(..., min_length=10 , max_length=1000)
    isStartUp: bool = Field(default=False)
    docUrl : Optional[str] = Field(default=None)
    reservedGroup : Optional[int] = Field(default=None)
    maxGroupNumber: Optional[int] = Field(default=1)
    createdAt : Optional[datetime] = Field(default=None)
    coSupervisor: Optional[int] = Field(default=None)
    

    model_config = ConfigDict(from_attributes=True)

class TopicCreate(TopicBase):
    status : Optional[TopicCreateStatus] = Field(default=TopicStatus.PENDING)
    tags: Optional[List[TopicTagAdd]] = Field(default_factory=list)


class TopicUpdate(BaseModel):
    id : int
    title: Optional[str] = Field(default=None , min_length=3 , max_length=100)
    description: Optional[str] = Field(default=None , min_length=10 , max_length=1000)
    isStartUp: Optional[bool] = Field(default=None)
    docUrl : Optional[str] = Field(default=None)
    status : Optional[TopicStatus] = Field(default=None)
    reservedGroup : Optional[int] = Field(default=None)
    maxGroupNumber: Optional[int] = Field(default=None)
    coSupervisor: Optional[int] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)

class TopicTagBase(BaseModel):
    label: Optional[str] = Field(default=None , min_length=1 , max_length=100)
    type: Optional[TagType] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)

class TopicTagResponse(TopicTagBase):
    id: int

class TopicTagAdd(TopicTagBase):
    pass

class TopicTagUpdate(TopicTagBase):
    pass


class TopicResponse(TopicBase):
    id: int
    createdBy: int
    manager : Optional[int] = Field(default=None)
    owner: Optional[UserPublic] = Field(default=None)
    status : Optional[TopicStatus] = Field(default=TopicStatus.PENDING)
    reason : Optional[str] = Field(default=None)
    tags: Optional[List[TopicTagResponse]] = Field(default_factory=list)


    # createdAt: datetime
    # updatedAt: datetime
    
class GetTopic(BaseModel):
    status: Optional[TopicStatus] = Field(default=None)
    createdBy: Optional[int] = Field(default=None)
    tags: Optional[List[TopicTagResponse]] = Field(default=None)
    
    model_config = ConfigDict(from_attributes=True)

class DecisionTopic(BaseModel):
    id : int
    status : TopicStatus
    managerId : Optional[int] = Field(default=None)
    reason : Optional[str] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)


class GetTopicsByTags(BaseModel):
    
        
    labels : List[str]

    model_config = ConfigDict(from_attributes=True)


class GetTopicsByOwner(TopicBase):
    id: int
    createdBy: int
    manager : Optional[int] = Field(default=None)

    status : Optional[TopicStatus] = Field(default=TopicStatus.PENDING)
    reservedGroup : Optional[int] = Field(default=None)

    actualGroupNumber : Optional[int] = Field(default=0)
    maxGroupNumber : Optional[int] = Field(default=1)
    
    decisionBy : Optional[int] = Field(default=None)
    reason : Optional[str] = Field(default=None)
    
    tags: Optional[List[TopicTagResponse]] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)