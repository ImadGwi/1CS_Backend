from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from auth.auth import RoleChecker
from typing import Annotated

from schemas.room import RoomCreate, RoomUpdate, RoomResponse, RoomScheduleResponse, RoomFreeRequest
from models.Users import UserRole, User
from services import room as room_service
from models.Paginate import PaginationResult
from db.database import get_db
from schemas.management import ManagementResponseFullJoin
router = APIRouter(
    prefix="/room",
    tags=["Room"]
)

# only admin can manage and admin+teacher+ student can read
allow_manage = RoleChecker([UserRole.ADMIN])
allow_read = RoleChecker([UserRole.TEACHER, UserRole.STUDENT, UserRole.ADMIN])

@router.post("",
    status_code=status.HTTP_201_CREATED,
    response_model=RoomResponse,
    description="Create a new room"
)
async def create_room(
    body: RoomCreate,
    current_user: User = Depends(allow_manage),
    db: AsyncSession = Depends(get_db)
):
    return await room_service.createRoomService(body, db)

@router.get("/all",
    response_model=PaginationResult[RoomResponse],
    description="Get all rooms"
)
async def get_all_rooms(
    page: Annotated[int, Query()] = 1,
    limit: Annotated[int, Query()] = 10,
    current_user: User = Depends(allow_read),
    db: AsyncSession = Depends(get_db)
):
    return await room_service.getAllRoomsService(db, page, limit)



@router.put("/{id}", response_model=RoomResponse)
async def update_room(
    id: int,
    body: RoomUpdate,
    current_user: User = Depends(allow_manage),
    db: AsyncSession = Depends(get_db)
):
    return await room_service.updateRoomService(db, id, body)

@router.delete("/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_room(
    id: int,
    current_user: User = Depends(allow_manage),
    db: AsyncSession = Depends(get_db)
):
    return await room_service.deleteRoomService(db, id)

@router.get("/{id}/schedule",
    response_model=RoomScheduleResponse,
    description="Get schedule of reservations for a room"
)
async def get_room_schedule(
    id: int,
    current_user: User = Depends(allow_read),
    db: AsyncSession = Depends(get_db)
):
    return await room_service.getRoomScheduleService(db, id)

@router.post("/free",
    response_model=list[RoomResponse],
    description="Get all rooms that are free in the specified datetime window"
)
async def get_free_rooms(
    body: RoomFreeRequest,
    current_user: User = Depends(allow_read),
    db: AsyncSession = Depends(get_db)
):
    return await room_service.getFreeRoomsService(db, body)


@router.get("/waited-groups",
    response_model=list[ManagementResponseFullJoin],
    description="Get all groups that are waiting for room assignment with accepted deffense"
)
async def get_waited_groups(
    # body: RoomFreeRequest,
    # current_user: User = Depends(allow_read),
    db: AsyncSession = Depends(get_db)
):
    return await room_service.getWaitedGroupsService(db)


@router.get("/{id}",
    response_model=RoomResponse,
    description="Get a room by id"
)
async def get_room(
    id: int,
    current_user: User = Depends(allow_read),
    db: AsyncSession = Depends(get_db)
):
    return await room_service.getRoomService(db, id)