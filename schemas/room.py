from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import datetime

class RoomBase(BaseModel):
    name: str = Field(..., max_length=50)
    capacity: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)

class RoomCreate(RoomBase):
    pass

class RoomUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=50)
    capacity: Optional[int] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)

class RoomResponse(RoomBase):
    id: int
    createdAt: datetime
    updatedAt: datetime

    model_config = ConfigDict(from_attributes=True)

class RoomSchedulePeriod(BaseModel):
    start: datetime
    end: datetime
    defenseId: int

    model_config = ConfigDict(from_attributes=True)

class RoomScheduleResponse(BaseModel):
    periods: List[RoomSchedulePeriod]
    firstReservation: Optional[datetime] = None
    lastReservation: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class RoomFreeRequest(BaseModel):
    startCheckDate: datetime
    endCheckDate: datetime

    model_config = ConfigDict(from_attributes=True)

