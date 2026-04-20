

from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from db.database import AsyncSession 

from models.JoinReq import JoinReq , JoinReqType ,JoinReqStatus
from models.Group import Group
from models.Year import Year
from models.Users import Student

from schemas.reqJoin import JoinReqResponse , JoinReqStudentResponse

from error.exceptions import BadRequestException , NotFoundException , ConflictException , UnauthorizedException


def canAcceptOrRejectRequestJoin(reqJoin , current_user , group):
    if reqJoin.reqType == JoinReqType.INVITE:
        if int(reqJoin.studentId) != int(current_user.id):
            return False
    elif reqJoin.reqType == JoinReqType.JOIN:
        if int(group.leaderId) != int(current_user.id):
            return False
    return True



async def sendRequestService(
    body,
    current_user,
    db: AsyncSession):
    if body.reqType == JoinReqType.JOIN:
        body.studentId = current_user.id  
    student = await db.execute(select(Student).where(Student.id == body.studentId))
    student = student.scalar_one_or_none()
    if not student:
        raise NotFoundException(resource="student")

    if student.groupId is not None:
        raise BadRequestException(detail="student already in a group")

    group = await db.execute(select(Group).where(Group.id == body.groupId))
    group = group.scalar_one_or_none()
    if not group:
        raise NotFoundException(resource="group")
    

    # if body.reqType == JoinReqType.JOIN:
    #     if current_user.id != student.id:
    #         raise UnauthorizedException(detail="You are not the student who sent this request")

    if body.reqType == JoinReqType.INVITE:
        if int(group.leaderId)!= int(current_user.id):
            raise UnauthorizedException(detail="You are not the leader of this group")   
        
    oldReq = await db.execute(select(JoinReq).where(JoinReq.studentId == body.studentId , JoinReq.groupId == body.groupId , JoinReq.status == JoinReqStatus.PENDING))
    oldReq = oldReq.scalar_one_or_none()
    if oldReq:
        raise ConflictException(resource="request join")

    newReqJoin = JoinReq(**body.model_dump())
    db.add(newReqJoin)
    await db.commit()
    await db.refresh(newReqJoin)

    return JoinReqResponse.model_validate(newReqJoin)


async def acceptRequestJoinService(
    reqId: int,
    current_user,
    db: AsyncSession):
    
    reqJoin = await db.execute(select(JoinReq).
                options(selectinload(JoinReq.student)).
                where(JoinReq.id == reqId))
    reqJoin = reqJoin.scalar_one_or_none()
    if not reqJoin or reqJoin.status != JoinReqStatus.PENDING:
        raise NotFoundException(resource="request join")
    

    group = await db.execute(select(Group).
                options(selectinload(Group.students)).
                where(Group.id == reqJoin.groupId))
    group = group.scalar_one_or_none()
    if not group:
        raise NotFoundException(resource="group")


    year = await db.execute(select(Year).order_by(Year.createdAt.desc()).limit(1))
    year = year.scalar_one_or_none()
    
    if not canAcceptOrRejectRequestJoin(reqJoin , current_user , group):
        raise UnauthorizedException(detail="You can not accept this request")

    if len(group.students)  >= year.maxGroupNumber:
        raise BadRequestException(detail="Group is full")

    if reqJoin.student.groupId is not None:
        raise BadRequestException(detail="Student already in a group")


    reqJoin.status = JoinReqStatus.ACCEPTED

    group.students.append(reqJoin.student)
    db.add(group)
    db.add(reqJoin)
    
    # Delete all other join requests for this student
    await db.execute(
        delete(JoinReq).where(
            JoinReq.studentId == reqJoin.studentId,
            JoinReq.id != reqJoin.id
        )
    )

    await db.commit()
    await db.refresh(group)
    return JoinReqResponse.model_validate(reqJoin)


async def rejectRequestJoinService(
    reqId: int,
    current_user,
    db: AsyncSession):
    
    reqJoin = await db.execute(select(JoinReq).where(JoinReq.id == reqId))
    reqJoin = reqJoin.scalar_one_or_none()
    if not reqJoin or reqJoin.status != JoinReqStatus.PENDING:
        raise NotFoundException(resource="request join")
        
    group = await db.execute(select(Group).
                options(selectinload(Group.students)).
                where(Group.id == reqJoin.groupId))
    group = group.scalar_one_or_none()
    if not group:
        raise NotFoundException(resource="group")
    
    if not canAcceptOrRejectRequestJoin(reqJoin , current_user , group):
        raise UnauthorizedException(detail="You can not reject this request")

    

    reqJoin.status = JoinReqStatus.REJECTED

    db.add(reqJoin)
    await db.commit()
    await db.refresh(reqJoin)
    return JoinReqResponse.model_validate(reqJoin)

#TODO: readit later
async def listGroupRequestsService(current_user, db: AsyncSession):
    student = await db.execute(select(Student).where(Student.id == current_user.id))
    student = student.scalar_one_or_none()

    if not student:
        raise NotFoundException(resource="student")

    if student.groupId is None:
        raise BadRequestException(detail="You are not in a group")

    group = await db.execute(select(Group).where(Group.id == student.groupId))
    group = group.scalar_one_or_none()

    if not group:
        raise NotFoundException(resource="group")

    if group.leaderId != current_user.id:
        raise UnauthorizedException(detail="You must be the leader of the group to see invitations")

    result = await db.execute(
        select(JoinReq).where(
            JoinReq.groupId == group.id,
            JoinReq.status == JoinReqStatus.PENDING
        )
    )
    reqs = result.scalars().all()
    return [JoinReqStudentResponse.model_validate(r) for r in reqs]


async def getPendingInvitesService(current_user, db: AsyncSession):
    """Return all pending INVITE requests sent TO the current student."""

    student = await db.execute(select(Student).where(Student.id == current_user.id))
    student = student.scalar_one_or_none()
    if not student:
        raise NotFoundException(resource="student")
    
    result = await db.execute(
        select(JoinReq).where(
            JoinReq.groupId == student.groupId,
            JoinReq.reqType == JoinReqType.JOIN,
            JoinReq.status == JoinReqStatus.PENDING
        ).options(selectinload(JoinReq.student))
    )
    reqs = result.scalars().all()
    return [JoinReqStudentResponse.model_validate(r) for r in reqs]


async def getReceivedRequestsService(current_user, db: AsyncSession):
    result = await db.execute(
        select(JoinReq).where(
            JoinReq.studentId == current_user.id,
            JoinReq.reqType == JoinReqType.INVITE,
            JoinReq.status == JoinReqStatus.PENDING
        ).options(selectinload(JoinReq.student))
    )
    reqs = result.scalars().all()
    return [JoinReqStudentResponse.model_validate(r) for r in reqs]