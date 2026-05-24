from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from schemas.management import ManagementResponseFullJoin
from schemas.room import RoomCreate, RoomUpdate, RoomResponse, RoomScheduleResponse, RoomSchedulePeriod, RoomFreeRequest
from models.Defense import Defense
from models.Management import Management
from models.Room import Room
from error.exceptions import NotFoundException
from utils.paginate import paginate
from models.Paginate import PaginationResult

async def createRoomService(room: RoomCreate, db: AsyncSession) -> RoomResponse:
    new_room = Room(**room.model_dump())
    db.add(new_room)
    await db.commit()
    await db.refresh(new_room)
    return RoomResponse.model_validate(new_room)

async def getRoomService(db: AsyncSession, id: int) -> RoomResponse:
    result = await db.execute(select(Room).where(Room.id == id))
    room = result.scalar_one_or_none()
    if not room:
        raise NotFoundException("Room")
    return RoomResponse.model_validate(room)

async def updateRoomService(db: AsyncSession, id: int, body: RoomUpdate) -> RoomResponse:
    result = await db.execute(select(Room).where(Room.id == id))
    room = result.scalar_one_or_none()
    if not room:
        raise NotFoundException("Room")
        
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(room, key, value)

    await db.commit()
    await db.refresh(room)
    
    return RoomResponse.model_validate(room)

async def deleteRoomService(db: AsyncSession, id: int):
    result = await db.execute(select(Room).where(Room.id == id))
    room = result.scalar_one_or_none()
    if not room:
        raise NotFoundException("Room")
    await db.delete(room)
    await db.commit()

async def getAllRoomsService(db: AsyncSession, page: int = 1, limit: int = 10) -> PaginationResult[RoomResponse]:
    query = select(Room)
    
    items, total = await paginate(db, query, page, limit)

    return PaginationResult(
        page=page,
        page_size=limit,
        total=total,
        total_pages=total // limit + (1 if total % limit > 0 else 0),
        items=items
    )

async def getRoomScheduleService(db: AsyncSession, id: int) -> RoomScheduleResponse:
    # verify room exists
    await getRoomService(db, id)

    from models.Defense import Defense
    
    result = await db.execute(
        select(Defense).where(Defense.defenseLocation == id)
                       .where(Defense.startDefenseDate.isnot(None))
                       .where(Defense.endDefenseDate.isnot(None))
                       .order_by(Defense.startDefenseDate)
    )
    defenses = result.scalars().all()

    periods = []
    first = None
    last = None

    for d in defenses:
        periods.append(RoomSchedulePeriod(start=d.startDefenseDate, end=d.endDefenseDate, defenseId=d.id))
        
        if first is None or d.startDefenseDate < first:
            first = d.startDefenseDate
        if last is None or d.endDefenseDate > last:
            last = d.endDefenseDate

    return RoomScheduleResponse(periods=periods, firstReservation=first, lastReservation=last)

async def getFreeRoomsService(db: AsyncSession, body: RoomFreeRequest) -> list[RoomResponse]:
    from models.Defense import Defense
    from utils.session import has_datetime_conflict

    # query all rooms
    rooms_result = await db.execute(select(Room))
    all_rooms = rooms_result.scalars().all()

    # query all defenses that have scheduling info
    defenses_result = await db.execute(
        select(Defense).where(Defense.defenseLocation.isnot(None))
                       .where(Defense.startDefenseDate.isnot(None))
                       .where(Defense.endDefenseDate.isnot(None))
    )
    all_defenses = defenses_result.scalars().all()

    free_rooms = []
    for room in all_rooms:
        is_free = True
        for defense in all_defenses:
            if defense.defenseLocation == room.id:
                # check using the utility function from utils as instructed
                if has_datetime_conflict(
                    body.startCheckDate,
                    body.endCheckDate,
                    defense.startDefenseDate,
                    defense.endDefenseDate
                ):
                    is_free = False
                    break
        if is_free:
            free_rooms.append(RoomResponse.model_validate(room))

    return free_rooms


async def getWaitedGroupsService(db: AsyncSession) -> list[ManagementResponseFullJoin]:
    result = await db.execute(
        select(Defense)
        .options(
            selectinload(Defense.management).selectinload(Management.group),
            selectinload(Defense.management).selectinload(Management.topic),
            selectinload(Defense.management).selectinload(Management.teacher),
        )
        .where(Defense.defenseLocation.is_(None))
        .where(Defense.startDefenseDate.is_(None))
        .where(Defense.endDefenseDate.is_(None))
    )

    defenses = result.scalars().all()

    waited_managements: list[ManagementResponseFullJoin] = []
    seen_management_ids: set[int] = set()

    for defense in defenses:
        management = defense.management
        if management is None or management.id in seen_management_ids:
            continue
        seen_management_ids.add(management.id)
        waited_managements.append(ManagementResponseFullJoin.model_validate(management))

    return waited_managements
