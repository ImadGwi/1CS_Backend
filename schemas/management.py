from pydantic import BaseModel  , ConfigDict
from typing import List , Optional
from datetime import datetime
from enum import Enum

class ManagementBase(BaseModel):
    groupId: int
    topicId: int
    managerId: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)
    

class ManagementCreate(ManagementBase):
    pass

class ManagementUpdate(ManagementBase):
    pass


class ManagementResponse(ManagementBase):
    id: int
    createdAt: datetime
    updatedAt: datetime