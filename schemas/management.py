from pydantic import BaseModel  , ConfigDict
from typing import List , Optional
from datetime import datetime
from enum import Enum
from schemas.group import GroupInfoResponse
from schemas.topic import TopicResponse
from schemas.user import TeacherPublic

class ManagementBase(BaseModel):
    groupId: int
    topicId: int
    managerId: Optional[int] = None
    otherManagers: Optional[list[int]] = None

    model_config = ConfigDict(from_attributes=True)
    
class AssignOtherManagers(BaseModel):
    managementId: int
    otherManagers: List[int]

    model_config = ConfigDict(from_attributes=True)
    

class ManagementCreate(ManagementBase):
    pass

class ManagementUpdate(ManagementBase):
    pass


class ManagementResponse(ManagementBase):
    id: int
    createdAt: datetime
    updatedAt: datetime

class ManagementResponseFullJoin(ManagementResponse):
    group: Optional[GroupInfoResponse | None] = None
    topic: Optional[TopicResponse | None] = None
    teacher: Optional[TeacherPublic | None] = None

class ManagementResponseFullJoinWithUnassigned(BaseModel):
    managements: List[ManagementResponseFullJoin]
    unassigned_groups: list[dict]