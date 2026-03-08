

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from schemas.hope import HopeCreate, HopeUpdate, HopeResponse
from models.Hope import Hope
from models.Users import User
from models.Group import Group
from models.Topic import Topic

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from error.exceptions import BadRequestException , UnauthorizedException


async def createHopeService(body: HopeCreate, current_user: User, db: AsyncSession):
    
    group = await db.execute(select(Group).where(Group.id == body.groupId))
    group = group.scalar_one_or_none()
    if not group:
        raise NotFoundException("Group")
    
    topic = await db.execute(select(Topic).where(Topic.id == body.topicId))
    topic = topic.scalar_one_or_none()
    if not topic:
        raise NotFoundException("Topic")
    
    if topic.status != TopicStatus.APPROVED:
        raise BadRequestException(detail="Topic is not approved")
    
    if group.leaderId != current_user.id:
        raise UnauthorizedException(detail="Only the leader of the group can decise the order of hope lising")
    
    same_order = await db.execute(select(Hope).where(Hope.groupId == body.groupId , Hope.order == body.order))
    same_order = same_order.scalar_one_or_none()
    if same_order:
        raise BadRequestException(detail="There is already a hope with this order")

    same_topic = await db.execute(select(Hope).where(Hope.groupId == body.groupId , Hope.topicId == body.topicId))
    same_topic = same_topic.scalar_one_or_none()
    if same_topic:
        raise BadRequestException(detail="The topic is already in hope list")

    #TODO: ensure that order of hope is in range 
    
    hope = Hope(**body.dict())
    db.add(hope)
    await db.commit()
    await db.refresh(hope)
    return hope
    
