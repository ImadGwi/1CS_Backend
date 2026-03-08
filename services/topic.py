

from models.Topic import Topic , TopicStatus
from schemas.topic import TopicCreate , TopicUpdate , TopicResponse
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional , List
from error.exceptions import NotFoundException
from models.Paginate import PaginationResult
from models.Users import UserRole
from models.Group import Group
from models.Management import Management
from schemas.management import ManagementResponse 
from utils.paginate import paginate
from error.exceptions import BadRequestException , UnauthorizedException

async def createTopicService(body: TopicCreate , current_user , db: AsyncSession):
    if body.status == TopicStatus.CLOSED and body.reservedGroup is None:
        raise BadRequestException(detail="reservedGroup must not be null when status is CLOSED")
    
    new_topic = Topic(
        title=body.title,
        description=body.description,
        createdBy=current_user.id,
        isStartUp=body.isStartUp,
        docUrl=body.docUrl,
        status=body.status,
        reservedGroup=body.reservedGroup,
        maxGroupNumber=body.maxGroupNumber,
    )

    db.add(new_topic)
    await db.commit()
    await db.refresh(new_topic)
    return TopicResponse.model_validate(new_topic)


async def getTopicByIdService(
    topicId: int,
    current_user,
    db: AsyncSession,
    ):
    result = await db.execute(
        select(Topic).where(Topic.id == topicId).options(selectinload(Topic.owner))
    )
    topic = result.scalar_one_or_none()
    if not topic:
        raise NotFoundException("Topic")
    return TopicResponse.model_validate(topic)



async def getTopicsService(
    status,
    page,
    page_size,      
    current_user,
    db
    ):
    
    query = select(Topic)

    if status:
        query = query.where(Topic.status == status)

    if createdBy:
        query = query.where(Topic.createdBy == createdBy)

    topics , total = await paginate(db , query , page , page_size)

    return PaginationResult(
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total // page_size + (1 if total % page_size else 0),
        items=topics
    )

    

async def updateTopicService(
    body,
    current_user,
    db
    ):

    topic = await db.execute(select(Topic).where(Topic.id == body.id))
    topic = topic.scalar_one_or_none()    
    if not topic:
        raise NotFoundException("Topic")
    
    if current_user.id != topic.createdBy:
        UnauthorizedException(detail="Only the owner of topic can update it ")

    update_data = body.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(topic, key, value)
    
    await db.commit()
    await db.refresh(topic)
    return TopicResponse.model_validate(topic)  




async def deleteTopicService(
    topicId,
    current_user,
    db
    ):
    topic = await db.execute(select(Topic).where(Topic.id == topicId))
    topic = topic.scalar_one_or_none()
    if not topic:
        raise NotFoundException("Topic")


    if current_user.id != topic.createdBy:
        UnauthorizedException(detail="Only the owner of topic can delete it  ")

    is_owner_pending = (
        current_user.role in (UserRole.TEACHER, UserRole.COMPANY) and
        topic.status == TopicStatus.PENDING and
        topic.createdBy == current_user.id
    )
    if current_user.role == UserRole.ADMIN or is_owner_pending:
        await db.delete(topic)
        await db.commit()
        return 
    else:
        raise UnauthorizedException(detail="You are not authorized to delete this topic")


async def decisionTopicService(
    body,
    current_user,
    db
    ):
    topic = await db.execute(select(Topic).where(Topic.id == body.id).options(selectinload(Topic.owner)))
    topic = topic.scalar_one_or_none()
    if not topic:
        raise NotFoundException("Topic")

    old_status = topic.status

    if topic.status not in [TopicStatus.PENDING , TopicStatus.CLOSED]:
        raise BadRequestException(detail="Topic is not in waiting state")

    

    if body.status not in [TopicStatus.APPROVED , TopicStatus.REJECTED]:
        raise BadRequestException(detail="Invalid status")

    topic.status = body.status
    topic.decisionBy = current_user.id

    if old_status == TopicStatus.CLOSED:
        #assign closed topic to reserved group  
       attachTopicService(
        body=ManagementCreate(
            topicId=body.id,
            groupId=topic.reservedGroup,
            managerId=topic.createdBy
        ),
        current_user=current_user,
        db=db
       )
    

    
    await db.commit()
    await db.refresh(topic)
    return TopicResponse.model_validate(topic)



async def attachTopicService(
    body,
    current_user,
    db
    ):

    topic = await db.execute(select(Topic).where(Topic.id == body.topicId))
    topic = topic.scalar_one_or_none()
    if not topic:
        raise NotFoundException(resource="Topic")
    if topic.status != TopicStatus.APPROVED:
        raise BadRequestException(detail="Topic is not approved")
    
    group = await db.execute(select(Group).where(Group.id == body.groupId))
    group = group.scalar_one_or_none()
    if not group:
        raise NotFoundException(resource="Group")

    if topic.actualGroupNumber >= topic.maxGroupNumber:
        raise BadRequestException(detail="Topic is full")
    
    management = Management(
        groupId=body.groupId,
        topicId=body.topicId,
        managerId=body.managerId,
    )
    
    db.add(management)
    topic.actualGroupNumber += 1
 
    await db.commit()
    
    await db.refresh(management)
    await db.refresh(topic)
    
    return ManagementResponse.model_validate(management)

