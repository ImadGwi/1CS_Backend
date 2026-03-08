from pydantic import BaseModel , ConfigDict 
from typing import List , Optional
from datetime import datetime


class HopeBase(BaseModel):
    topicId: int
    groupId: int
    order: int

    model_config = ConfigDict(from_attributes=True)

class HopeCreate(HopeBase):
    pass

class HopeUpdate(HopeBase):
    pass

class HopeResponse(HopeBase):
    id: int
    createdAt: datetime
    updatedAt: datetime

    topic: Optional["Topic"] = None
    group: Optional["Group"] = None
