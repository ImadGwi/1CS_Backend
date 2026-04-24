from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from auth.auth import RoleChecker
from typing import Annotated

from schemas.defense import DefenseCreate, DefenseUpdate, DefenseResponse, DefenseFullJoin , DefenseDecision
from models.Users import UserRole, User
from services import defense as defense_service
from models.Paginate import PaginationResult
from db.database import get_db
from typing import List


router = APIRouter(
    prefix="/defense",
    tags=["Defense"]
)

allow_manage = RoleChecker([UserRole.ADMIN])
allow_admin_teacher = RoleChecker([UserRole.ADMIN, UserRole.TEACHER])
allow_teacher = RoleChecker([UserRole.TEACHER])
allow_read = RoleChecker([UserRole.TEACHER, UserRole.STUDENT, UserRole.ADMIN])

@router.post("",
    status_code=status.HTTP_201_CREATED,
    response_model=DefenseResponse,
    description="""
    Create a new defense.
    By instruction,
    all jury IDs are assumed to exist and no 
    room conflict checks are performed.\n
    for jury type : 
    - head : 
    - examiner : 
    - other : 
    """
)
async def create_defense(
    body: DefenseCreate,
    current_user: User = Depends(allow_teacher),
    db: AsyncSession = Depends(get_db)
):
    return await defense_service.createDefenseService(body, db)


@router.get("/all",
    response_model=PaginationResult[DefenseResponse | DefenseFullJoin],
    description="Get all defenses. Provide fullJoin=true to expand management."
)
async def get_all_defenses(
    fullJoin: Annotated[bool, Query()] = False,
    page: Annotated[int, Query()] = 1,
    limit: Annotated[int, Query()] = 10,
    current_user: User = Depends(allow_read),
    db: AsyncSession = Depends(get_db)
):
    return await defense_service.getAllDefensesService(db, fullJoin, page, limit)


@router.get("/me",
    response_model=List[DefenseResponse | DefenseFullJoin],
    description="Get all defenses. Provide fullJoin=true to expand management."
)
async def get_my_defenses(
    fullJoin: Annotated[bool, Query()] = False,
    current_user: User = Depends(allow_teacher),
    db: AsyncSession = Depends(get_db)
):
    return await defense_service.getMyDefensesService(current_user=current_user , db=db, fullJoin=fullJoin)


@router.get("/{id}",
    response_model=DefenseResponse | DefenseFullJoin,
    description="Get a defense by id. Provide fullJoin=true to expand management."
)
async def get_defense(
    id: int,
    fullJoin: Annotated[bool, Query()] = False,
    current_user: User = Depends(allow_read),
    db: AsyncSession = Depends(get_db)
):
    return await defense_service.getDefenseService(db, id, fullJoin)


@router.put("/{id}", response_model=DefenseResponse)
async def update_defense(
    id: int,
    body: DefenseUpdate,
    current_user: User = Depends(allow_admin_teacher),
    db: AsyncSession = Depends(get_db)
):
    return await defense_service.updateDefenseService(db, id, body)

@router.put("/{id}/demand", response_model=DefenseResponse)
async def demand_defense(
    id: int,
    current_user: User = Depends(allow_teacher),
    db: AsyncSession = Depends(get_db)
):
    return await defense_service.demandDefenseService(db, id , current_user.id)

@router.put("/{id}/decision", response_model=DefenseResponse)
async def decision_defense(
    id: int,
    body: DefenseDecision,
    current_user: User = Depends(allow_manage),
    db: AsyncSession = Depends(get_db)
):
    return await defense_service.decisionDefenseService(db, id , current_user.id)


@router.delete("/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_defense(
    id: int,
    current_user: User = Depends(allow_manage),
    db: AsyncSession = Depends(get_db)
):
    return await defense_service.deleteDefenseService(db, id)
