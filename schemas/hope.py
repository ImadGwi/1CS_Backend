from pydantic import BaseModel , ConfigDict 
from typing import List , Optional , TYPE_CHECKING
from datetime import datetime

if TYPE_CHECKING:
    from schemas.topic import TopicResponse 
    from schemas.group import GroupResponse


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

    # topic: Optional[TopicResponse | None] = None
    # group: Optional[GroupResponse | None] = None

# HopeResponse.model_rebuild()
