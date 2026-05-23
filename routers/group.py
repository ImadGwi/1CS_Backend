from routers.hope import allow_admin
from fastapi import APIRouter, Depends , status 

from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db

from models.Users import User , UserRole
from auth.auth import CurrentUser , RoleChecker

from schemas.group import GroupCreate
from services import group

router = APIRouter(
    tags=["group"],
    prefix="/group",
)
allow_students = RoleChecker([UserRole.STUDENT])
allow_teachers = RoleChecker([UserRole.TEACHER])
allow_admin = RoleChecker([UserRole.ADMIN])
allow_admin_teacher = RoleChecker([UserRole.ADMIN , UserRole.TEACHER])
@router.post("" ,
             status_code=status.HTTP_201_CREATED, 
             description="Create a new group")
async def create_group_router(
    body:GroupCreate,
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):

    return await group.createGroupService(body , current_user , db)


@router.post("/leave" ,status_code=status.HTTP_200_OK, description="Leave a group")
async def leave_group_router(
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await group.leaveGroupService(current_user , db)

@router.post("/kick-off/{studentId}" ,status_code=status.HTTP_200_OK, description="Kick off a student from a group")
async def kick_off_router(
    studentId: int,
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await group.kickOffService(current_user , studentId, db)

@router.delete("/{groupId}" ,status_code=status.HTTP_200_OK, description="Delete a group")
async def delete_group_router(
    groupId: int,
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await group.deleteGroupService(current_user , groupId, db)




@router.get("/me" ,status_code=status.HTTP_200_OK, description="Get current user's group and members")
async def get_my_group_router(
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await group.getGroupService(current_user, db)

@router.get("/incomplete" ,status_code=status.HTTP_200_OK, description="Get all incomplete groups")
async def get_incomplete_groups_router(
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await group.getAllIncompleteGroupsService(current_user, db)

@router.get("/managed/me" ,status_code=status.HTTP_200_OK, description="Get all  groups managed by me")
async def get_managed_groups_router(
    current_user = Depends(allow_teachers),
    db: AsyncSession = Depends(get_db),
    ):
    return await group.getManagedGroupsService(current_user, db)

@router.get("/all" ,status_code=status.HTTP_200_OK, description="Get all  groups")
async def get_all_groups_router(
    current_user = Depends(allow_admin_teacher),
    db: AsyncSession = Depends(get_db),
    ):
    return await group.getAllGroupsService(db)

@router.get("/{groupId}" ,status_code=status.HTTP_200_OK, description="Get a group by id")
async def get_group_by_id_router(
    groupId: int,
    # current_user = Depends(allow_admin_teacher),
    db: AsyncSession = Depends(get_db),
    ):
    return await group.getGroupByIdService(groupId, db)