from pydantic import BaseModel , ConfigDict 
from typing import List , Optional
from datetime import datetime

from models.Notifications import NotificationType


class NotificationBase(BaseModel):
    userId: int
    title: str
    message: str
    type: NotificationType
    
    model_config = ConfigDict(from_attributes=True)


class NotificationCreate(NotificationBase):
    pass


class NotificationResponse(NotificationBase):
    id: int
    isRead: bool
    createdAt: datetime
    
    