from fastapi import APIRouter , Depends , Cookie  , status , Query , File , UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db
from auth.auth import CurrentUser , RoleChecker , CurrentUser2
from typing import Annotated , List
from schemas.user import UserListItem , UserPublic,TeacherPublic
from models.Users import UserRole , User ,Student , Teacher
from models.Paginate import PaginationResult
from error.exceptions import BadRequestException
from  services import admin
from schemas.admin import ChangeStateUser , GetUsersBy , GetUserByAtt
from schemas.auth import RegisterCsvResponse , Register
from sqlalchemy import select
from pydantic import EmailStr
from error.exceptions import NotFoundException

allow_admins_only = RoleChecker([UserRole.ADMIN , UserRole.SUPER_ADMIN])
allow_admin_only = RoleChecker([UserRole.ADMIN])
allow_admin_teacher = RoleChecker([UserRole.ADMIN , UserRole.TEACHER])

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    # dependencies=[Depends(allow_admins_only)]

)


@router.post(
    "/register" ,
    response_model=UserPublic , 
    status_code=status.HTTP_201_CREATED,
    description="Register (student or teacher) users must be admin or above"
    )
async def register(
    register: Register ,
    current_user: Annotated[CurrentUser , Depends(allow_admins_only)] = None,
    db: AsyncSession = Depends(get_db)
    ):


    return await admin.registerService(current_user , register , db)


@router.post(
    "/register-csv" ,   
    status_code=status.HTTP_201_CREATED,
    response_model=RegisterCsvResponse,
    description="Register (student or teacher) users from a CSV file must be admin or above"
    )
async def register_csv_router(
    current_user: Annotated[CurrentUser , Depends(allow_admins_only)] = None,
    register_data: UploadFile = File(...) ,
    db: AsyncSession = Depends(get_db)
    ):

    return await admin.registerCsvService( current_user , register_data , db)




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
    current_user:CurrentUser,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=1000),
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
    current_user:CurrentUser , 
    db: AsyncSession = Depends(get_db)
    ):
    return await admin.changeStateUserService(db , current_user , id , request_body.newState)


@router.post(
    "/user-by-any-attribute",
    # response_model=UserPublic, 
    status_code=status.HTTP_200_OK,
    description="""
    Get all users by any attribute
    send None for any attribute to get all users
    send True for isActive to get all active users
    send False for isActive to get all inactive users
    """
)
async def get_all_users_by_any_attribute(
    body : GetUserByAtt,
    # current_user:CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    return await admin.getAllUsersByAnyAttributeService( body,db)

#endpoint for test will be deleted
@router.get(
    "/test-fetch-user",
    status_code=status.HTTP_200_OK
)
async def get_user(
    db: AsyncSession = Depends(get_db)
):
    #TODO: delete this endpoint
    user = await  db.execute(select(Student).where(Student.id == 4))
    user = user.scalar_one_or_none()
    # user.remove_attribute("password")


    user_dict = user.__dict__
    user_dict.pop("_sa_instance_state")
    user_dict.pop("password")
    return user_dict

@router.get(
    "/teachers/search/by-email",
    response_model=PaginationResult[TeacherPublic],
    status_code=status.HTTP_200_OK,
    description="Search teachers by email (partial match) with pagination"
)
async def search_teachers_by_email(
    email: str = Query(..., min_length=1),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=1000),
    isActive: bool | None = Query(default=None, description="Filter by active status"),
    current_user: Annotated[CurrentUser, Depends(allow_admin_teacher)] = None,
    db: AsyncSession = Depends(get_db)
):
    return await admin.searchTeachersByEmailService(
        db=db,
        email=email,
        page=page,
        page_size=page_size,
        isActive=isActive
    )


@router.get(
    "/teachers/search/by-email/exact",
    response_model=TeacherPublic,
    status_code=status.HTTP_200_OK,
    description="Get a single teacher by exact email match"
)
async def search_teacher_by_exact_email(
    email: EmailStr = Query(),
    current_user: Annotated[CurrentUser, Depends(allow_admin_teacher)] = None,
    db: AsyncSession = Depends(get_db)
):

    teacher = await admin.searchTeachersByEmailExactService(db=db, email=email)
    
    if not teacher:
        raise NotFoundException(resource=f"Teacher with email {email}")
    
    return TeacherPublic.model_validate(teacher)
