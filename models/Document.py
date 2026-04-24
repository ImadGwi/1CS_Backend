from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, Boolean, DateTime , Float , ForeignKey , CheckConstraint , Date  , Enum as SAEnum
from datetime import datetime , date
from typing import List, TYPE_CHECKING
from enum import Enum



class DocumentEx(str , Enum):
    PDF = "pdf"
    DOC = "doc"
    DOCX = "docx"
    DOT = "dot"
    PNG = "png"
    JPG = "jpg"
    WEBP = "webp"
    
   

class DocumentType(str , Enum):
    ADVANCE = "advance"
    FINAL_REPORT = "final_report"
    LIVRABLE = "livrable"
    DEFENSE_SLIDE = "defense_slide"
    
    

class Document(Base):
    __tablename__ = "documents"
    id: Mapped[int] = mapped_column(primary_key=True , index=True , autoincrement=True)
    title: Mapped[str] = mapped_column(String(255))
    content: Mapped[str | None] = mapped_column(String(255), nullable=True)
    docType: Mapped[DocumentType] = mapped_column(SAEnum(DocumentType))
    url: Mapped[str] = mapped_column(String(255))

    senderId: Mapped[int] = mapped_column(Integer, ForeignKey("users.id") , nullable=False)
    receiverId: Mapped[int] = mapped_column(Integer, ForeignKey("users.id") , nullable=True)
    groupId: Mapped[int] = mapped_column(Integer, ForeignKey("groups.id") , nullable=True)

    extension: Mapped[DocumentEx | None] = mapped_column(String(20), nullable=True)
    
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    