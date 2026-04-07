from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from models.Message import MessageType


class MessageSend(BaseModel):
    messageType: MessageType
    content: Optional[str] = None      # required when messageType == text
    fileUrl: Optional[str] = None      # required when messageType == image | pdf

    model_config = ConfigDict(from_attributes=True)


class SenderInfo(BaseModel):
    id: int
    fullName: str
    role: str

    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    id: int
    groupId: int
    senderId: int
    sender: SenderInfo
    messageType: MessageType
    content: Optional[str] = None
    fileUrl: Optional[str] = None
    createdAt: datetime
    isReadByMe: bool = False

    model_config = ConfigDict(from_attributes=True)


class UnreadCountResponse(BaseModel):
    groupId: int
    unreadCount: int

    model_config = ConfigDict(from_attributes=True)
