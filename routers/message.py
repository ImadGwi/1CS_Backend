from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db
from auth.auth import CurrentUser, get_current_user_ws, RoleChecker
from models.Users import UserRole

from schemas.message import MessageSend
from services import message as message_service
from utils.connection_manager import manager

router = APIRouter(
    tags=["message"],
    prefix="/message",
)

allow_students_and_teachers = RoleChecker([UserRole.STUDENT, UserRole.TEACHER])


# ---------------------------------------------------------------------------
# REST endpoints
# ---------------------------------------------------------------------------

@router.get("/group/{groupId}", status_code=status.HTTP_200_OK)
async def get_group_messages_router(
    groupId: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=1000),
    current_user=Depends(allow_students_and_teachers),
    db: AsyncSession = Depends(get_db),
):
    """Fetch paginated message history for a group."""
    return await message_service.getGroupMessagesService(groupId, current_user, db, page, page_size)


@router.post("/group/{groupId}/read", status_code=status.HTTP_200_OK)
async def mark_messages_read_router(
    groupId: int,
    current_user=Depends(allow_students_and_teachers),
    db: AsyncSession = Depends(get_db),
):
    """Mark all unread messages in a group as read for the current user."""
    return await message_service.markMessagesReadService(groupId, current_user, db)


@router.get("/unread-count", status_code=status.HTTP_200_OK)
async def get_unread_count_router(
    current_user=Depends(allow_students_and_teachers),
    db: AsyncSession = Depends(get_db),
):
    """Return unread message count per group for the current user."""
    return await message_service.getUnreadCountService(current_user, db)


# ---------------------------------------------------------------------------
# WebSocket endpoint
# ---------------------------------------------------------------------------

@router.websocket("/ws/group/{groupId}")
async def group_chat_websocket(
    websocket: WebSocket,
    groupId: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Real-time group chat via WebSocket.
    Auth: pass JWT as query param ?token=<jwt>
    Send JSON: { "messageType": "text"|"image"|"pdf", "content": "...", "fileUrl": "..." }
    """
    # Must accept first — closing before accept() causes HTTP 403
    await websocket.accept()

    # Authenticate
    current_user = await get_current_user_ws(websocket, db)
    if not current_user:
        await websocket.send_json({"error": "Unauthorized"})
        await websocket.close(code=4001)
        return

    # Validate membership
    try:
        await message_service._assert_group_member(groupId, current_user, db)
    except Exception as e:
        await websocket.send_json({"error": str(e)})
        await websocket.close(code=4003)
        return

    if websocket not in manager.rooms[groupId]:
        manager.rooms[groupId].append(websocket)
    try:
        while True:
            data = await websocket.receive_json()

            try:
                body = MessageSend(**data)
                await message_service.sendMessageService(
                    groupId=groupId,
                    body=body,
                    current_user=current_user,
                    db=db,
                    ws_manager=manager,
                )
            except Exception as e:
                # Handle both validation errors and service-level exceptions (BadRequest, Unauthorized, etc.)
                error_msg = str(e)
                if hasattr(e, "detail"):
                    error_msg = e.detail
                await websocket.send_json({"error": error_msg})
                continue

    except WebSocketDisconnect:
        manager.disconnect(groupId, websocket)

    # finally:
    #     manager.disconnect(groupId, websocket)
