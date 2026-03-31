from pydantic import BaseModel , ConfigDict, model_validator, computed_field
from typing import Optional , List 
from models.Year import Year
from datetime import datetime,date,UTC

class YearCreate(BaseModel):
    startDate: date 
    endDate: date
    maxGroupNumber : int
    isStartUpAllowed : bool = False
    maxStartUpNumber : int | None = None 

    @model_validator(mode="after")
    def end_after_start(self):
        if self.endDate <= self.startDate:
            raise ValueError("endDate must be after startDate")
        return self
    
class YearResponse(BaseModel):
    startDate: date 
    endDate: date
    maxGroupNumber : int
    isStartUpAllowed : bool = False
    maxStartUpNumber : int | None = None 
    
    model_config = ConfigDict(from_attributes=True)
    
    @computed_field
    @property
    def isActive(self) -> bool:
        # This is where the magic happens. No DB column needed.
        now = date.today()
        return self.startDate <= now <= self.endDate



class YearModify(BaseModel):
    id : int 
    startDate: date | None = None 
    endDate: date | None = None 
    maxGroupNumber : int| None = None 
    isStartUpAllowed : bool | None = None 
    maxStartUpNumber : int | None = None 
    
    model_config = ConfigDict(from_attributes=True)