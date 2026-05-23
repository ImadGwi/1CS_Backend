from typing import Annotated

from error.exceptions import BadRequestException , NotFoundException
from error.exceptions import UnauthorizedException , BadRequestException 

from sqlalchemy import select , delete, update
from sqlalchemy.orm import selectinload
from db.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from models.Users import User , Student , UserRole
from models.Group import Group
from models.Document import Document
from models.Topic import Topic
from models.JoinReq import JoinReq , JoinReqStatus , JoinReqType
from models.Session import SessionTypes
from models.Management import Management
from models.Annonce import Annonce
from schemas.group import GroupCreate , GroupResponse

from auth.auth import CurrentUser
from schemas.user import StudentPublic
from utils.session import is_current_session
from models.Notifications import Notification , NotificationType
from schemas.notifications import NotificationResponse , NotificationCreate
from services.notification import createNotificationService

async def createGroupService(
    group:GroupCreate,
    current_user,
    db: AsyncSession ,
    ):

    if not await is_current_session(SessionTypes.TEAM_FORMATION , db) :
        raise BadRequestException("Team formation session is not active")


    result = await db.execute(
        select(Student).where(Student.id == current_user.id)
    )
    student = result.scalar_one_or_none()

    if not student or student.role != UserRole.STUDENT:
        raise UnauthorizedException("Leader must be a student")

    if student.groupId is not None:
        raise BadRequestException("You are already in a group")

    
    newGroup = Group(
        title=group.title,
        leaderId=current_user.id,
        students=[student]
    )
    db.add(newGroup)
    await db.flush()
    await db.refresh(newGroup)

    student.groupId = newGroup.id
    db.add(student)
    await db.commit()


    result = await db.execute(
        select(Group)
        .options(selectinload(Group.students))
        .where(Group.id == newGroup.id)
    )
    group_with_students = result.scalar_one()
    
    return GroupResponse.model_validate(group_with_students)



# async def updateGroupService(
#     group:GroupUpdate,
#     current_user,
#     db: AsyncSession,
#     ):
#     result = await db.execute(
#         select(Group).where(Group.id == current_user.groupId)
#     )
#     group = result.scalar_one_or_none()
#     if not group:
#         raise NotFoundException("Group")
#     group.title = group.title
#     db.add(group)
#     await db.commit()
#     await db.refresh(group)
#     return GroupResponse.model_validate(group)


async def leaveGroupService(current_user , db: AsyncSession):
    if not await is_current_session(SessionTypes.TEAM_FORMATION , db) :
        raise BadRequestException("Team formation session is not active")
    
    student = await db.execute(
        select(Student).where(Student.id == current_user.id)
    )
    student = student.scalar_one_or_none()

    if student.groupId is None:
        raise BadRequestException("You are not in a group")

    group = await db.execute(
        select(Group)
        .options(selectinload(Group.students))
        .where(Group.id == student.groupId)
    )
    group = group.scalar_one_or_none()
   

    if int(group.leaderId) == int(current_user.id):
        if len(group.students) > 1:
            raise BadRequestException(
                "You can't leave the group because you are the leader, "
                "you must transfer the leadership to another student first"
                )
        else:
            # await db.delete(group)
            #delte req join

            await db.execute(
                update(Document)
                .where(Document.groupId == group.id)
                .values(groupId=None)
            )

            await db.execute(
                update(Management)
                .where(Management.groupId == group.id)
                .values(groupId=None)
            )

            await db.execute(
                update(Topic)
                .where(Topic.reservedGroup == group.id)
                .values(reservedGroup=None)
            )
            await db.execute(
                delete(JoinReq).where(JoinReq.groupId == group.id)
            )
            await db.execute(
                delete(JoinReq).where(JoinReq.studentId == student.id)
            )
            await db.execute(
                delete(Annonce).where(Annonce.groupId == group.id)
            )
            student.groupId = None
            

            
            await db.delete(group)
            await db.commit()
            return {"message": "Group deleted successfully"}
    else:
        student.groupId = None
        db.add(student)
        await db.commit()
        return {"message": "Group left successfully"}
    
    
    
async def kickOffService(current_user , studentId: int, db: AsyncSession):
    if not await is_current_session(SessionTypes.TEAM_FORMATION , db) :
        raise BadRequestException("Team formation session is not active")

    leader = await db.execute(select(Student).where(Student.id == current_user.id))
    leader = leader.scalar_one_or_none()


    group = await db.execute(
        select(Group)
        .options(selectinload(Group.students))
        .where(Group.id == leader.groupId)
    )
    group = group.scalar_one_or_none()

    if not group:
        raise NotFoundException("Group")

    if int(group.leaderId) != int(leader.id):
        raise UnauthorizedException("You are not the leader of this group")
    
    if int(current_user.id) == int(studentId):
        raise BadRequestException("You can't kick yourself off")

    student = await db.execute(
        select(Student).where(Student.id == studentId)
    ) 
    student = student.scalar_one_or_none()

    if not student:
        raise NotFoundException("Student")

    if not student.groupId or student.groupId != group.id:
        raise BadRequestException("Student is not in your group")

    #TODO: Notify student that he is kicked-off (notification sys)

    await createNotificationService(db=db , 
    notification=NotificationCreate(
        userId= studentId,
        title= "Kicked off from a group",
        message=f"You have been kicked off from a group by {leader.fullName} " ,
        type= NotificationType.KICK_OFF

    ))



    student.groupId = None
    db.add(student)
    await db.commit()
    return {"message": "Student kicked off successfully"}


async def getGroupService(current_user , db: AsyncSession):

    user = await db.execute(select(User).where(User.id == current_user.id))
    user = user.scalar_one_or_none()
    if not user:
        raise NotFoundException("User")
    result = await db.execute(
        select(Group)
        .options(selectinload(Group.students))
        .where(Group.id == user.groupId)
    )
    group = result.scalar_one_or_none()
    if not group:
        raise NotFoundException("Group")
    return GroupResponse.model_validate(group)


async def getGroupMembersService(current_user , db: AsyncSession):
    result = await db.execute(
        select(Student).where(Student.groupId == current_user.groupId)
    )
    students = result.scalars().all()
    return [StudentPublic.model_validate(student) for student in students]


async def deleteGroupService(
    current_user , 
    groupId: int,
    db: AsyncSession
    ):
    result = await db.execute(
        select(Group).where(Group.id == current_user.groupId)
    )
    group = result.scalar_one_or_none()
    if not group:
        raise NotFoundException("Group")
    await db.delete(group)
    await db.commit()
    return {"message": "Group deleted successfully"}

async def getAllGroupService(
    db:AsyncSession
    ):
    groups = await db.execute(select(Group).options(selectinload(Group.students)))
    groups = groups.scalars().all()
    return [GroupResponse.model_validate(group) for group in groups]


async def getAllIncompleteGroupsService(current_user, db: AsyncSession):
    if not await is_current_session(SessionTypes.TEAM_FORMATION , db) :
        raise BadRequestException("Team formation session is not active")

    student = await db.execute(
        select(Student).where(Student.id == current_user.id)
    )
    student = student.scalar_one_or_none()

    if student and student.groupId is not None:
        raise BadRequestException("You already have a group")

    # Fetch group IDs where current student already has a pending JOIN request
    pending_reqs_result = await db.execute(
        select(JoinReq.groupId).where(
            JoinReq.studentId == current_user.id,
            JoinReq.reqType == JoinReqType.JOIN,
            JoinReq.status == JoinReqStatus.PENDING
        )
    )
    excluded_group_ids = set(pending_reqs_result.scalars().all())

    from services.year import myUnivYear
    active_year = await myUnivYear(db)
    max_students = active_year.maxGroupNumber if active_year else 4

    result = await db.execute(
        select(Group)
        .options(selectinload(Group.students))
    )
    groups = result.scalars().all()

    incomplete_groups = [
        g for g in groups
        if len(g.students) < max_students and g.id not in excluded_group_ids
    ]

    return [GroupResponse.model_validate(g) for g in incomplete_groups]


async def getManagedGroupsService(current_user, db: AsyncSession):
    result = await db.execute(
        select(Management.groupId).where(Management.managerId == current_user.id)
    )
    ids = result.scalars().all()
    groups = await db.execute(
        select(Group)
        .options(selectinload(Group.students))
        .where(Group.id.in_(ids))
    )
    groups = groups.scalars().all()
    return [GroupResponse.model_validate(group) for group in groups]
    

async def getAllGroupsService(db: AsyncSession):
    result = await db.execute(
        select(Group)
        .options(selectinload(Group.students))
    )
    groups = result.scalars().all()
    return [GroupResponse.model_validate(group) for group in groups]
    

async def auto_create_monome_groups_for_ungrouped_students(db: AsyncSession) -> int:
    students_result = await db.execute(
        select(Student).where(
            Student.groupId.is_(None),
            Student.isActive.is_(True),
        )
    )
    students_without_group = students_result.scalars().all()

    created_count = 0
    for student in students_without_group:
        new_group = Group(
            title=f"Monome {student.studentId}",
            leaderId=student.id,
            students=[student],
        )
        db.add(new_group)
        await db.flush()

        student.groupId = new_group.id
        db.add(student)
        created_count += 1
    
    await db.commit()

    return created_count


async def getGroupByIdService(groupId: int, db: AsyncSession):
    result = await db.execute(
        select(Group)
        .options(selectinload(Group.students))
        .where(Group.id == groupId)
    )
    group = result.scalar_one_or_none()
    if not group:
        raise NotFoundException("Group")
    return GroupResponse.model_validate(group)