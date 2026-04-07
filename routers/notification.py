from  fastapi import APIRouter , Depends , HTTPException , status
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db
from auth.auth import get_current_user


from models.Users import User
from schemas.notifications import NotificationCreate , NotificationResponse

from services import notification
from typing import List

router = APIRouter(
    prefix="/notification",
    tags=["notification"]
)




@router.post("/create" , response_model=NotificationResponse)
async def create_notification(
    body: NotificationCreate,
    db: AsyncSession = Depends(get_db),
    # current_user: User = Depends(get_current_user)
    ):
    
    return await notification.createNotificationService(db, body)




@router.get("" , response_model=List[NotificationResponse])
async def get_notifications(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await notification.getNotificationsService(db, current_user.id)


@router.put("/mark-as-read/{id}" , response_model=NotificationResponse)
async def mark_as_read(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await notification.markAsReadService(db, notificationId=id, userId=current_user.id)