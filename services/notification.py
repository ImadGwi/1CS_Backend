from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from models.Notifications import Notification , NotificationType
from schemas.notifications import NotificationCreate , NotificationResponse
from error.exceptions import NotFoundException , BadRequestException




async def createNotificationService(db: AsyncSession, notification: NotificationCreate):
    
    
    new_notification = Notification(**notification.model_dump())
    db.add(new_notification)
    # await db.commit()
    await db.flush()
    return NotificationResponse.model_validate(new_notification)

async def createNotificationNoCommitService(db: AsyncSession, notification: NotificationCreate):
    
    
    new_notification = Notification(**notification.model_dump())
    db.add(new_notification)
    await db.commit()
    # await db.flush()
    return NotificationResponse.model_validate(new_notification)


async def getNotificationsService(db: AsyncSession, userId: int):
    result = await db.execute(select(Notification).where(Notification.userId == userId))
    
    notifications = result.scalars().all()
    
    return [NotificationResponse.model_validate(notification) for notification in notifications]

async def markAsReadService(db: AsyncSession ,notificationId: int, userId: int):
    result = await db.execute(select(Notification).where(Notification.id == notificationId))
    notification = result.scalar_one_or_none()
    if not notification:
        raise NotFoundException("Notification")

    if notification.userId != userId:
        raise UnauthorizedException("You are not authorized to read this notification")
    
    if notification.isRead:
        raise BadRequestException("Notification is already read")
    
    notification.isRead = True
    db.add(notification)
    await db.commit()
    return NotificationResponse.model_validate(notification)