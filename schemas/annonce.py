from pydantic import BaseModel , ConfigDict , Field
from typing import Optional
from datetime import datetime


class AnnonceBase(BaseModel):
    title: str
    content: str
    groupId: int    
    model_config = ConfigDict(from_attributes=True)


class AnnonceCreate(AnnonceBase):
    pass

class AnnonceUpdate(AnnonceBase):
    pass

class AnnonceResponse(AnnonceBase):
    id: int
    createdAt: datetime
    updatedAt: datetime

