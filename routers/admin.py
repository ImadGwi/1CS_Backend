from fastapi import APIRouter , Depends , Cookie  , status , Query
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db
from auth.auth import CurrentUser , RoleChecker
from typing import Annotated , List
from schemas.user import UserListItem , UserPublic
from models.Users import UserRole , User
from models.Paginate import PaginationResult
from error.exceptions import BadRequestException
import services.admin as admin
from schemas.admin import ChangeStateUser , GetUsersBy


allow_admins_only = RoleChecker([UserRole.ADMIN , UserRole.SUPER_ADMIN])

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(allow_admins_only)]

)

allow_super_admins_only = RoleChecker([UserRole.SUPER_ADMIN])


# @router.get(
#     "/users" , 
#     response_model=PaginationResult[UserPublic | StudentPublic | TeacherPublic],
#     status_code=status.HTTP_200_OK,
#     description="Get all users"
#     )
# async def get_all_users(
#     page: int = Query(default=1, ge=1),
#     page_size: int = Query(default=10, ge=1, le=100),
#     role: UserRole | None = Query(default=None, alias="status"),
#     current_user: Annotated[CurrentUser , Depends(allow_admins_only)] = None,
#     db: AsyncSession = Depends(get_db)
#     ):

#     if current_user.role == UserRole.ADMIN and role in [UserRole.SUPER_ADMIN , UserRole.ADMIN] : 
#         raise BadRequestException("You are not authorized to get all users")
#     return await admin.getAllUsersByRoleService(db , role , page , page_size)



@router.post(
    "/user-by-status" ,
    response_model=PaginationResult[UserListItem], 
    status_code=status.HTTP_200_OK,
    description="""
    Get all users by status
    send None for isActive to get all users
    send True for isActive to get all active users
    send False for isActive to get all inactive users
    """
    )
    
async def get_all_active_users(
    body : GetUsersBy,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: Annotated[CurrentUser , Depends(allow_admins_only)] = None,
    db: AsyncSession = Depends(get_db)
    ):
    if current_user.role == UserRole.ADMIN and body.role in [UserRole.SUPER_ADMIN , UserRole.ADMIN] : 
        raise BadRequestException("You are not authorized to get all users")
    return await admin.getAllUsersByRoleService(db , body.role , page , page_size , body.isActive)




@router.patch(
    "/change-state-user/{id}" , 
    response_model=UserPublic , 
    status_code=status.HTTP_200_OK,
    description="Change the state of a user"
    )
async def change_state_user(
    request_body: ChangeStateUser,
    id: int,
    current_user: Annotated[CurrentUser , Depends(allow_admins_only)] = None,
    db: AsyncSession = Depends(get_db)
    ):
    return await admin.changeStateUserService(db , current_user , id , request_body.newState)