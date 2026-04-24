from pydantic import BaseModel , ConfigDict
from typing import Optional
from datetime import datetime
from models.Document import DocumentType


class DocumentBase(BaseModel):
    title: str
    content: Optional[str] = None
    docType: DocumentType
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


class DocumentByType(BaseModel):
    docType: DocumentType

    model_config = ConfigDict(from_attributes=True)