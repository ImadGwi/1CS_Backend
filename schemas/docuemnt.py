from pydantic import BaseModel , ConfigDict
from typing import Optional
from datetime import datetime


class DocumentBase(BaseModel):
    title: str
    content: Optional[str] = None
    docType: str
    url: str
    extension: str
    
    groupId: Optional[int] = None
    receiverId: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)
    

class DocumentCreate(DocumentBase):
    pass


class DocumentResponse(DocumentBase):
    id: int
    senderId: int

    createdAt: datetime
    updatedAt: datetime