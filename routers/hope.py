from fastapi import APIRouter, Depends , status , Query

from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db


from models.Users import User , UserRole
from auth.auth import RoleChecker

from schemas.hope import HopeCreate, HopeUpdate, HopeResponse
from schemas.group import GroupWithHopeResponse
from models.Paginate import PaginationResult
from services import hope

from typing import List

allow_students = RoleChecker([UserRole.STUDENT])
allow_admin = RoleChecker([UserRole.ADMIN])
allow_read_hope = RoleChecker([UserRole.STUDENT , UserRole.ADMIN])

router = APIRouter(
    prefix="/hope",
    tags=["hope"]
)

@router.post("",
    status_code=status.HTTP_201_CREATED,
    response_model=HopeResponse,
    description="Create a hope"
    )
async def create_hope_router(
    body: HopeCreate,
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await hope.createHopeService(body , current_user , db)


@router.get("/all",
    status_code=status.HTTP_200_OK,
    response_model=PaginationResult[GroupWithHopeResponse],
    description="Get all hopes for all groups sorted by order ")
async def get_all_groups_with_hopes_router(
    page:int = Query(default=1,ge=1),
    size:int = Query(default=10,ge=1),  
    # current_user = Depends(allow_admin),
    db: AsyncSession = Depends(get_db),
    ):
    return await hope.getAllGroupsWithHopesService(page , size , db)


@router.get("/{groupId}",
    status_code=status.HTTP_200_OK,
    response_model=List[HopeResponse],
    description="Get all hepe for specify groupe sorted by order ")
async def get_hopes_by_group_router(
    groupId:int,
    current_user = Depends(allow_read_hope),
    db: AsyncSession = Depends(get_db),
    ):
    return await hope.getHopesByGroupService(groupId , current_user , db)
    
