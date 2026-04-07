

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError

from typing import List

from schemas.hope import HopeCreate, HopeUpdate, HopeResponse
from models.Hope import Hope
from models.Users import User , UserRole
from models.Group import Group
from models.Topic import Topic , TopicStatus
from models.Session import SessionTypes
from utils.session import is_current_session
from error.exceptions import BadRequestException , UnauthorizedException ,NotFoundException

from utils.paginate import paginate 
from models.Paginate import PaginationResult



async def createHopeService(body: HopeCreate, current_user: User, db: AsyncSession):
    
    if not await is_current_session(SessionTypes.TOPIC_SELECTION , db) :
        raise BadRequestException("Topic selection session is not active")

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

    same_topic = await db.execute(select(Hope).where(Hope.groupId == body.groupId , Hope.topicId == body.topicId))
    same_topic = same_topic.scalar_one_or_none()
    if same_topic:
        raise BadRequestException(detail="The topic is already in hope list")
    
    same_order = await db.execute(select(Hope).where(Hope.groupId == body.groupId , Hope.order == body.order))
    same_order = same_order.scalar_one_or_none()
    if same_order:
        raise BadRequestException(detail="There is already a hope with this order")

    

    #TODO: ensure that order of hope is in range 
    
    hope = Hope(**body.model_dump())
    db.add(hope)
    await db.commit()

    #     query = (
    #     select(Hope)
    #     .where(Hope.id == hope.id)
    #     .options(
    #         selectinload(Hope.topic).selectinload(Topic.owner),
    #         selectinload(Hope.group).selectinload(Group.students),
    #     )
    # )    


    #     result = await db.execute(query)
    #     hope = result.scalar_one()

    await db.refresh(hope)
    return HopeResponse.model_validate(hope)
    return HopeResponse.model_validate(hope)


async def getHopesByGroupService(groupId , current_user:User , db)-> List[HopeResponse]:

    user = await db.execute(select(User).where(User.id==current_user.id))
    user = user.scalar_one_or_none()

    if user.role == UserRole.STUDENT:
        if user.groupId != groupId:
            raise UnauthorizedException(detail="You are not a member of this group")
    
    hopes = await db.execute(select(Hope).where(Hope.groupId == groupId).order_by(Hope.order))
    hopes = hopes.scalars().all()
    return [HopeResponse.model_validate(hope) for hope in hopes]




async def getAllGroupsWithHopesService(page:int , size:int , db:AsyncSession):
    
    query = (
        select(Group)
        .options(
            selectinload(Group.hopes)
        )
    )
    
    groups , total = await paginate(db , query , page , size)
    
    return PaginationResult(
        page=page,
        page_size=size,
        total=total,
        total_pages=total // size + (1 if total % size else 0),
        items=groups
    )