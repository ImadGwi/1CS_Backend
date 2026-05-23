

from models.Topic import Topic , TopicStatus
from schemas.topic import TopicCreate , TopicUpdate , TopicResponse
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional , List
from error.exceptions import NotFoundException
from models.Paginate import PaginationResult
from models.Users import UserRole , User  , Teacher
from models.Group import Group
from models.Hope import Hope
from models.Management import Management
from models.TopicTag import TopicTag
from models.Session import SessionTypes
from schemas.management import ManagementResponse , ManagementResponseFullJoin , ManagementCreate , ManagementResponseFullJoinWithUnassigned
from schemas.topic import TopicTagAdd , TopicTagUpdate , TopicTagResponse , GetTopicsByOwner
from utils.paginate import paginate
from error.exceptions import BadRequestException , UnauthorizedException, ConflictException
from utils.update_model import update_model
import utils.list_op as list_op
from utils.session import is_current_session
from services import  group 
from services import notification
from schemas.notifications import NotificationCreate
from models.Notifications import NotificationType

async def createTopicService(body: TopicCreate , current_user , db: AsyncSession):
    if not await is_current_session(SessionTypes.TOPIC_SUBMISSION,db):
        raise BadRequestException(detail="Topic submission session is not active")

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
    new_topic_ret = await db.execute(select(Topic).where(Topic.id == new_topic.id).options(selectinload(Topic.tags), selectinload(Topic.owner)))
    new_topic_ret = new_topic_ret.scalar_one_or_none()
    return TopicResponse.model_validate(new_topic_ret)
    # return new_topic_ret


async def getTopicByIdService(
    topicId: int,
    db: AsyncSession,
    ):
    result = await db.execute(
        select(Topic).where(Topic.id == topicId).options(selectinload(Topic.owner)).options(selectinload(Topic.tags))
    )
    topic = result.scalar_one_or_none()
    if not topic:
        raise NotFoundException("Topic")
    return TopicResponse.model_validate(topic)

async def getAllTopicsService(
    db:AsyncSession,
    ):

    topics = await db.execute(select(Topic))
    topics = topics.scalars().all()
    return [TopicResponse.model_validate(topic) for topic in topics]


async def getTopicsService(
    body,
    page,
    page_size,      
    db
    ):
    
    query = select(Topic).options(selectinload(Topic.owner)).options(selectinload(Topic.tags))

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


async def getTopicsByTagsService(
    body,
    page,
    page_size,
    db
    ):
    
    query = select(Topic).options(
        selectinload(Topic.tags),
        selectinload(Topic.owner)
    )

    if body.labels and len(body.labels) > 0:
        for label in body.labels:
            query = query.where(Topic.tags.any(TopicTag.label.ilike(f"%{label}%")))

    items, total = await paginate(db, query, page, page_size)

    return PaginationResult(
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total // page_size + (1 if total % page_size else 0),
        items=items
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



async def updateTagService(tagId, body, db , current_user):

    result = await db.execute(
        select(TopicTag).where(TopicTag.id == tagId).options(selectinload(TopicTag.topic))
    )
    tag = result.scalar_one_or_none()

    if not tag:
        raise NotFoundException("Tag")

    if current_user.id != tag.topic.createdBy:
        raise UnauthorizedException(detail="Only the owner of topic can update it ")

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

    if not await is_current_session(SessionTypes.TOPIC_SUBMISSION,db):
        raise BadRequestException(detail="Topic submission session is not active")

    topic = await db.execute(select(Topic).where(Topic.id == body.id))
    topic = topic.scalar_one_or_none()    
    if not topic:
        raise NotFoundException("Topic")
    
    if current_user.id != topic.createdBy:
        raise UnauthorizedException(detail="Only the owner of topic can update it ")
    if topic.status == TopicStatus.APPROVED :
        raise BadRequestException(detail="Approved Topic can't be updated")

#TODO : chack this condition 
    if topic.reservedGroup :
        topic.status = TopicStatus.CLOSED
    else:
        topic.status = TopicStatus.PENDING

    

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

    is_owner_pending = (
        current_user.role in (UserRole.TEACHER, UserRole.COMPANY) and
        topic.status == TopicStatus.PENDING and
        topic.createdBy == current_user.id
    )

    if not (current_user.role == UserRole.ADMIN or is_owner_pending):
        raise UnauthorizedException(detail="You are not authorized to delete this topic")

    assigned_management = await db.execute(
        select(Management).where(Management.topicId == topicId)
    )
    if assigned_management.scalar_one_or_none():
        raise ConflictException(
            resource="Topic",
            field="assigned to a group and cannot be deleted",
        )

    await db.execute(delete(Hope).where(Hope.topicId == topicId))
    await db.execute(delete(TopicTag).where(TopicTag.topic_id == topicId))
    await db.delete(topic)
    await db.commit()
    return


async def decisionTopicService(
    body,
    current_user,
    db
    ):
    topic = await db.execute(select(Topic).where(Topic.id == body.id).options(selectinload(Topic.owner)).options(selectinload(Topic.tags)))
    topic = topic.scalar_one_or_none()
    if not topic:
        raise NotFoundException("Topic")
    
    createdBy = await db.execute(select(User).where(User.id == topic.createdBy))
    createdBy = createdBy.scalar_one_or_none()
    
    if createdBy.role == UserRole.COMPANY:
        if not body.managerId:
            raise BadRequestException(detail="Manager id is required for topic created by company")
        topic.manager = body.managerId
    elif createdBy.role == UserRole.TEACHER:
        topic.manager = topic.createdBy
    else:
        raise BadRequestException(detail="Invalid createdBy role")

    old_status = topic.status

    if topic.status not in [TopicStatus.PENDING , TopicStatus.CLOSED]:
        raise BadRequestException(detail="Topic is not in waiting state")

    

    if body.status not in [TopicStatus.APPROVED , TopicStatus.REJECTED]:
        raise BadRequestException(detail="Invalid status")

    topic.status = body.status
    topic.decisionBy = current_user.id
    if body.status == TopicStatus.REJECTED:
        topic.manager = None
        if not body.reason:
            raise BadRequestException(detail="Reason is required for rejected topic")
        topic.reason = body.reason

    if old_status == TopicStatus.CLOSED:
        #assign closed topic to reserved group  
       await attachTopicService(
        body=ManagementCreate(
            topicId=body.id,
            groupId=topic.reservedGroup,
            managerId=topic.manager
        ),
        db=db
       )
       
        
    

    
    await db.commit()
    await db.refresh(topic)
    return TopicResponse.model_validate(topic)



async def attachTopicService(
    body,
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

    existing_topic_management = await db.execute(
        select(Management).where(Management.topicId == body.topicId)
    )
    existing_topic_management = existing_topic_management.scalar_one_or_none()
    if existing_topic_management:
        raise BadRequestException(detail="Topic is already assigned to another group")

    if topic.actualGroupNumber >= topic.maxGroupNumber:
        raise BadRequestException(detail="Topic is full")
    
    if body.managerId:
        teacher = await db.execute(select(Teacher).where(Teacher.id == body.managerId))
        teacher = teacher.scalar_one_or_none()
        if not teacher:
            raise NotFoundException(resource="Teacher")
        
        body.otherManagers = [managerId for managerId in body.otherManagers if managerId != body.managerId]
    else:
        body.otherManagers = []
    
    body.otherManagers = list(set(body.otherManagers))

    mng = await db.execute(select(Management).where(Management.groupId == body.groupId))
    mng = mng.scalar_one_or_none()
    if mng:
        raise BadRequestException(detail="Group already has a topic assigned")
    
    management = Management(
        groupId=body.groupId,
        topicId=body.topicId,
        managerId=topic.manager,
        otherManagers=body.otherManagers
    )

    await notification.createNotificationNoCommitService(
        db=db,
        notification=NotificationCreate(
            userId=group.leaderId,
            title="Topic Assigned",
            message=f"Topic '{topic.title}' has been assigned to your group: '{group.title}'",
            type=NotificationType.TOPIC_ATTACHEMENT
        )
    )
    
    db.add(management)
    topic.actualGroupNumber += 1
 
    await db.commit()
    
    await db.refresh(management)
    await db.refresh(topic)
    
    return ManagementResponse.model_validate(management)

async def assignOtherManagersService(
    body,
    current_user,
    db
    ):

    management = await db.execute(select(Management).where(Management.id == body.managementId))
    management = management.scalar_one_or_none()
    
    if not management:
        raise NotFoundException(resource="Management")
    
    for managerId in body.otherManagers:
        teacher = await db.execute(select(Teacher).where(Teacher.id == managerId))
        teacher = teacher.scalar_one_or_none()
        if not teacher:
            raise NotFoundException(resource="Teacher")
    body.otherManagers = [managerId for managerId in body.otherManagers if managerId != management.managerId]
        
    # Assign the list of IDs directly since it's a JSON column
    if management.otherManagers:
        management.otherManagers.extend(body.otherManagers)
    else:
        management.otherManagers = body.otherManagers

    #ensure value into json att are unique
    management.otherManagers = list(set(management.otherManagers))

    await db.commit()
    await db.refresh(management)

    return ManagementResponse.model_validate(management)

async def attachTopicNoCommitService(
    body,
    db
    ):

    topic = await db.execute(select(Topic).where(Topic.id == body.topicId))
    topic = topic.scalar_one_or_none()
    if not topic:
        raise NotFoundException(resource="Topic")
    if topic.status != TopicStatus.APPROVED:
        return False
    
    group = await db.execute(select(Group).where(Group.id == body.groupId))
    group = group.scalar_one_or_none()
    if not group:
        return False

    existing_topic_management = await db.execute(
        select(Management).where(Management.topicId == body.topicId)
    )
    existing_topic_management = existing_topic_management.scalar_one_or_none()
    if existing_topic_management:
        return False

    if topic.actualGroupNumber >= topic.maxGroupNumber:
        return False
    
    management = Management(
        groupId=body.groupId,
        topicId=body.topicId,
        managerId=body.managerId,
    )
    
    db.add(management)
    topic.actualGroupNumber += 1
 
    await db.flush()
    await db.refresh(management)
    await db.refresh(topic)  

    return True

async def randomAttachService(
    # current_user,
    db:AsyncSession,
    unique_topics_only: bool = False,
    )-> List[ManagementResponse]:

    # Fetch ORM objects instead of Response models to allow actualGroupNumber to be updated
    topics_res = await db.execute(
        select(Topic).where(Topic.status == TopicStatus.APPROVED, Topic.reservedGroup.is_(None))
    )
    topics = list(topics_res.scalars().all())

    groups_res = await db.execute(select(Group))
    groups = list(groups_res.scalars().all())

    # filter out groups that already have topics assigned
    assigned_managements = await db.execute(select(Management.groupId))
    assigned_group_ids = set(assigned_managements.scalars().all())

    groups = [g for g in groups if g.id not in assigned_group_ids]

    available_topics = [
        topic
        for topic in topics
        if max(0, topic.maxGroupNumber - topic.actualGroupNumber) > 0
    ]
    shuffled_duplicated_topics = list_op.shuffle_list(available_topics)
    shuffled_groups = groups
    # shuffled_groups = list_op.shuffle_list(groups)

    for group in shuffled_groups:
        if not shuffled_duplicated_topics:
            break
        topic = list_op.pop_random(shuffled_duplicated_topics)
        
        create = await db.execute(select(User).where(User.id == topic.createdBy))
        create = create.scalar_one_or_none()

        if create.role == UserRole.TEACHER:
            managerId = topic.createdBy
        else:
            managerId = 1
       
        management = Management(
            groupId=group.id,
            topicId=topic.id,
            managerId=topic.manager
        )
        db.add(management)
        topic.actualGroupNumber += 1

    await db.commit()
    
    #get all managements with full join
    managements = await db.execute(select(Management)
        .options(selectinload(Management.group),
                 selectinload(Management.topic).selectinload(Topic.tags),
                 selectinload(Management.teacher)))
    managements = managements.scalars().all()



    return [ManagementResponseFullJoin.model_validate(management) for management in managements]



    
async def topAvgAttachService(
    db:AsyncSession,
    includeAll:bool,
    sortedBy:str="avg",
    )-> List[ManagementResponseFullJoin]:

    groups_res = await db.execute(select(Group)
    .options(selectinload(Group.students)
    ,selectinload(Group.hopes).options(selectinload(Hope.topic))))
    groups = list(groups_res.scalars().all())


    # filter out groups that already have topics assigned
    assigned_managements = await db.execute(select(Management.groupId))
    assigned_group_ids = set(assigned_managements.scalars().all())

    groups = [g for g in groups if g.id not in assigned_group_ids]

    group_avg = []
    for group in groups:
        group_avg.append({
            "groupId": group.id,
            "title": group.title,
            "avg": round(sum([student.avgNote for student in group.students]) / len(group.students), 2) if includeAll else max([student.avgNote for student in group.students]),
            "hopes": group.hopes
        })        
        

    group_avg = sorted(group_avg, key=lambda x: x[sortedBy], reverse=True)

    #extrcat hopes from group_avg keep them sorted by avg and sort each hope from same group by order
    # i think this part is unused i will work without it 
    hopes = []
    for group in group_avg:
        hopes_group = sorted(group["hopes"], key=lambda x: x.order, reverse=False)
        hopes.extend(hopes_group)
    
    unassigned_groups = []
    for group in group_avg:
        hopes_group = sorted(group["hopes"], key=lambda x: x.order, reverse=False)
        for i , hope in enumerate(hopes_group):
            is_last_hope = i == len(hopes_group) - 1
            isSuccess = await attachTopicNoCommitService(
                body=ManagementCreate(
                    topicId=hope.topicId,
                    groupId=group["groupId"],
                    managerId=hope.topic.manager
                ),
                db=db,
            )
            if isSuccess:
                break
            else:
                if is_last_hope:
                    clean_group = {
                        "groupId": group["groupId"],
                        "title": group["title"],
                    }

                    unassigned_groups.append(clean_group)

    await db.commit()
    
    #get all managements with full join
    managements = await db.execute(select(Management)
        .options(selectinload(Management.group),
                 selectinload(Management.topic).selectinload(Topic.tags),
                 selectinload(Management.teacher))
                 )
    managements = managements.scalars().all()



    # return [ManagementResponseFullJoin.model_validate(management) for management in managements]

    # return group_avg
    return ManagementResponseFullJoinWithUnassigned(managements=[ManagementResponseFullJoin.model_validate(management) for management in managements ] , unassigned_groups=unassigned_groups)
    
    
    return group_avg
# 


async def getTopicsByOwnerService(current_user , db):
    topics = await db.execute(select(Topic).where(Topic.createdBy == current_user.id)
    .options(selectinload(Topic.tags)
    , selectinload(Topic.owner)))
    topics = topics.scalars().all()
    return [TopicResponse.model_validate(topic) for topic in topics]
    
