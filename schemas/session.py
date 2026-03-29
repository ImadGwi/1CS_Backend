from pydantic import BaseModel , ConfigDict, model_validator, computed_field
from typing import Optional , List 
from models.Session import Session,SessionTypes
from datetime import datetime,date,UTC


class SessionCreate(BaseModel):
    startDate: datetime 
    endDate: datetime
    sessionType: SessionTypes
    year_id: int

    @model_validator(mode="after")
    def end_after_start(self):
        if self.endDate <= self.startDate:
            raise ValueError("endDate must be after startDate")
        return self

class SessionUpdate(BaseModel):
    startDate: datetime | None = None
    endDate: datetime | None = None
    sessionType : SessionTypes | None = None 

    @model_validator(mode="after")
    def end_after_start(self):
        if self.endDate is not None and self.startDate is not None:
            if self.endDate <= self.startDate:
                raise ValueError("endDate must be after startDate")
        return self

class SessionResponse(BaseModel):
    id: int
    startDate: datetime
    endDate: datetime
    sessionType: SessionTypes
    year_id: int

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def isActive(self) -> bool:
        # This is where the magic happens. No DB column needed.
        now = datetime.now(UTC)
        return self.startDate <= now <= self.endDate

