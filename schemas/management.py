from pydantic import BaseModel  , ConfigDict , Field
from typing import List , Optional
from datetime import datetime
from enum import Enum
from schemas.group import GroupInfoResponse
from schemas.topic import TopicResponse
from schemas.user import TeacherPublic
from models.Management import ProgressStatus

class ManagementBase(BaseModel):
    groupId: int
    topicId: int
    managerId: Optional[int] = None
    otherManagers: Optional[list[int]] = None
    progress: Optional[float] = None
    progressStatus: Optional[ProgressStatus] = ProgressStatus.IN_PROGRESS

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

class UpdateProgress(BaseModel):
    progress: float = Field(..., ge=0, le=100 )

    model_config = ConfigDict(from_attributes=True)

class UpdateStatus(BaseModel):
    progressStatus: ProgressStatus

    model_config = ConfigDict(from_attributes=True)