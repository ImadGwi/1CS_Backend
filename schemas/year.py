from pydantic import BaseModel , ConfigDict, model_validator, computed_field
from typing import Optional , List 
from models.Year import Year
from datetime import datetime,date,UTC

class YearCreate(BaseModel):
    startDate: datetime 
    endDate: datetime
    maxGroupNum : int
    isStartupAllowed : bool = False
    maxStrtpNum : int | None = None 

    @model_validator(mode="after")
    def end_after_start(self):
        if self.endDate <= self.startDate:
            raise ValueError("endDate must be after startDate")
        return self
    
class YearResponse(BaseModel):
    startDate: datetime 
    endDate: datetime
    maxGroupNum : int
    isStartupAllowed : bool 
    maxStrtpNum : int | None = None 
    
    model_config = ConfigDict(from_attributes=True)
    
    @computed_field
    @property
    def isActive(self) -> bool:
        # This is where the magic happens. No DB column needed.
        now = datetime.now(UTC)
        return self.startDate <= now <= self.endDate



class YearModify(BaseModel):
    id : int 
    startDate: datetime | None = None 
    endDate: datetime| None = None 
    maxGroupNum : int| None = None 
    isStartupAllowed : bool | None = None 
    maxStrtpNum : int | None = None 
    
    model_config = ConfigDict(from_attributes=True)