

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
from models.TopicTag import TopicTag
from schemas.management import ManagementResponse 
from schemas.topic import TopicTagAdd , TopicTagUpdate , TopicTagResponse
from utils.paginate import paginate
from error.exceptions import BadRequestException , UnauthorizedException
from utils.update_model import update_model

async def createTopicService(body: TopicCreate , current_user , db: AsyncSession):
    if body.status == TopicStatus.CLOSED and body.reservedGroup is None:
        raise BadRequestException(detail="reservedGroup must not be null when status is CLOSED")
    
    tags = [
    TopicTag(**tag.model_dump())
    for tag in body.tags
    ]
    new_topic = Topic(
        title=body.title,
        description=body.description,
        createdBy=current_user.id,
        isStartUp=body.isStartUp,
        docUrl=body.docUrl,
        status=body.status,
        reservedGroup=body.reservedGroup,
        maxGroupNumber=body.maxGroupNumber,
        tags=tags
    )

    db.add(new_topic)
    await db.commit()
    new_topic = await db.execute(select(Topic).where(Topic.id == new_topic.id).options(selectinload(Topic.tags)))
    new_topic = new_topic.scalar_one_or_none()
    return TopicResponse.model_validate(new_topic)


async def getTopicByIdService(
    topicId: int,
    current_user,
    db: AsyncSession,
    ):
    result = await db.execute(
        select(Topic).where(Topic.id == topicId).options(selectinload(Topic.owner)).options(selectinload(Topic.tags))
    )
    topic = result.scalar_one_or_none()
    if not topic:
        raise NotFoundException("Topic")
    return TopicResponse.model_validate(topic)



async def getTopicsService(
    body,
    page,
    page_size,      
    current_user,
    db
    ):
    
    query = select(Topic)

    if body.status:
        query = query.where(Topic.status == body.status)

    if body.createdBy:
        query = query.where(Topic.createdBy == body.createdBy)

    if body.tags:
        for tag in body.tags:
            query = query.where(Topic.tags.any(TopicTag.label == tag.label))

    topics , total = await paginate(db , query , page , page_size)

    return PaginationResult(
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total // page_size + (1 if total % page_size else 0),
        items=topics
    )


async def addTagService(
    topicId: int,
    body: List[TopicTagAdd],
    current_user,
    db: AsyncSession,
):
    topic = await db.execute(select(Topic).where(Topic.id == topicId).options(selectinload(Topic.tags)))
    topic = topic.scalar_one_or_none()
    if not topic:
        raise NotFoundException("Topic")
    
    if current_user.id != topic.createdBy:
        raise UnauthorizedException(detail="Only the owner of topic can add tags to it ")

    new_tags = []
    for tag in body:
        new_tags.append(TopicTag(
            label=tag.label,
            type=tag.type
        ))
    topic.tags.extend(new_tags)
    await db.commit()
    await db.refresh(topic)
    return TopicResponse.model_validate(topic)    



async def updateTagService(tagId, body, current_user, db):

    result = await db.execute(
        select(TopicTag).where(TopicTag.id == tagId)
    )
    tag = result.scalar_one_or_none()

    if not tag:
        raise NotFoundException("Tag")

    # update_data = body.model_dump(exclude_unset=True)

    # tag = update_model(tag, update_data)
    tag.label = body.label
    tag.type = body.type
    
    await db.commit()
    await db.refresh(tag)
    return TopicTagResponse.model_validate(tag)    
        
  
    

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
        raise UnauthorizedException(detail="Only the owner of topic can update it ")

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

