from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.mysql import insert as mysql_insert

from models.Message import Message, MessageType
from models.MessageRead import MessageRead
from models.Users import User, Student, UserRole
from models.Group import Group
from models.Management import Management
from models.Paginate import PaginationResult

from schemas.message import MessageSend, MessageResponse, SenderInfo, UnreadCountResponse

from error.exceptions import NotFoundException, UnauthorizedException, BadRequestException
from utils.paginate import paginate
from utils.connection_manager import ConnectionManager

from datetime import datetime


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _assert_group_member(groupId: int, current_user: User, db: AsyncSession) -> None:
    """
    Raises UnauthorizedException if the current user is not a member of the group.
    Members = students whose groupId matches OR the teacher assigned via Management.
    """
    group_result = await db.execute(select(Group).where(Group.id == groupId))
    group = group_result.scalar_one_or_none()
    if not group:
        raise NotFoundException(resource="Group")

    if current_user.role == UserRole.STUDENT:
        student_result = await db.execute(select(Student).where(Student.id == current_user.id))
        student = student_result.scalar_one_or_none()
        if not student or student.groupId != groupId:
            raise UnauthorizedException("You are not a member of this group")

    elif current_user.role == UserRole.TEACHER:
        mgmt_result = await db.execute(
            select(Management).where(
                and_(Management.groupId == groupId, Management.managerId == current_user.id)
            )
        )
        mgmt = mgmt_result.scalar_one_or_none()
        if not mgmt:
            raise UnauthorizedException("You are not the manager of this group")

    else:
        # Admins / super-admins are not group members — block them at service level
        raise UnauthorizedException("Only students and teachers can access group messages")


def _build_message_response(message: Message, current_user_id: int) -> MessageResponse:
    is_read = any(r.userId == current_user_id for r in message.reads)
    return MessageResponse(
        id=message.id,
        groupId=message.groupId,
        senderId=message.senderId,
        sender=SenderInfo(
            id=message.sender.id,
            fullName=message.sender.fullName,
            role=message.sender.role,
        ),
        messageType=message.messageType,
        content=message.content,
        fileUrl=message.fileUrl,
        createdAt=message.createdAt,
        isReadByMe=is_read or message.senderId == current_user_id,
    )


# ---------------------------------------------------------------------------
# Services
# ---------------------------------------------------------------------------

async def sendMessageService(
    groupId: int,
    body: MessageSend,
    current_user: User,
    db: AsyncSession,
    ws_manager: ConnectionManager,
) -> MessageResponse:
    await _assert_group_member(groupId, current_user, db)

    # Validate content vs type
    if body.messageType == MessageType.TEXT:
        if not body.content or not body.content.strip():
            raise BadRequestException("content is required for text messages")
    else:
        if not body.fileUrl or not body.fileUrl.strip():
            raise BadRequestException("fileUrl is required for image/pdf messages")

    new_message = Message(
        groupId=groupId,
        senderId=current_user.id,
        messageType=body.messageType,
        content=body.content,
        fileUrl=body.fileUrl,
        createdAt=datetime.now(),
    )
    db.add(new_message)
    await db.commit()
    await db.refresh(new_message)

    # Eagerly reload with sender + reads for response building
    result = await db.execute(
        select(Message)
        .options(selectinload(Message.sender), selectinload(Message.reads))
        .where(Message.id == new_message.id)
    )
    message = result.scalar_one()

    response = _build_message_response(message, current_user.id)

    # Broadcast to all WS clients in the room
    await ws_manager.broadcast(groupId, response.model_dump(mode="json"))

    return response


async def getGroupMessagesService(
    groupId: int,
    current_user: User,
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
) -> PaginationResult:
    await _assert_group_member(groupId, current_user, db)

    query = (
        select(Message)
        .options(selectinload(Message.sender), selectinload(Message.reads))
        .where(Message.groupId == groupId)
        .order_by(Message.createdAt.asc())
    )

    items, total = await paginate(db, query, page, page_size)

    serialized = [_build_message_response(m, current_user.id) for m in items]

    return PaginationResult(
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total // page_size + (1 if total % page_size else 0),
        items=serialized,
    )


async def markMessagesReadService(
    groupId: int,
    current_user: User,
    db: AsyncSession,
) -> dict:
    await _assert_group_member(groupId, current_user, db)

    # Fetch all messages in this group not yet read by current user
    already_read_subq = (
        select(MessageRead.messageId)
        .where(MessageRead.userId == current_user.id)
        .scalar_subquery()
    )

    unread_result = await db.execute(
        select(Message.id)
        .where(
            and_(
                Message.groupId == groupId,
                Message.senderId != current_user.id,       # no need to mark own messages
                Message.id.not_in(already_read_subq),
            )
        )
    )
    unread_ids = unread_result.scalars().all()

    if unread_ids:
        now = datetime.now()
        reads = [
            MessageRead(messageId=msg_id, userId=current_user.id, readAt=now)
            for msg_id in unread_ids
        ]
        db.add_all(reads)
        await db.commit()

    return {"markedAsRead": len(unread_ids)}


async def getUnreadCountService(
    current_user: User,
    db: AsyncSession,
) -> list[UnreadCountResponse]:
    """
    Return unread message count for each group the current user belongs to.
    """
    # Determine which groupIds this user has access to
    group_ids: list[int] = []

    if current_user.role == UserRole.STUDENT:
        student_result = await db.execute(select(Student).where(Student.id == current_user.id))
        student = student_result.scalar_one_or_none()
        if student and student.groupId:
            group_ids = [student.groupId]

    elif current_user.role == UserRole.TEACHER:
        mgmt_result = await db.execute(
            select(Management.groupId).where(Management.managerId == current_user.id)
        )
        group_ids = list(mgmt_result.scalars().all())

    if not group_ids:
        return []

    already_read_subq = (
        select(MessageRead.messageId)
        .where(MessageRead.userId == current_user.id)
        .scalar_subquery()
    )

    results = []
    for gid in group_ids:
        count_result = await db.execute(
            select(func.count()).where(
                and_(
                    Message.groupId == gid,
                    Message.senderId != current_user.id,
                    Message.id.not_in(already_read_subq),
                )
            )
        )
        count = count_result.scalar() or 0
        results.append(UnreadCountResponse(groupId=gid, unreadCount=count))

    return results
