from fastapi import APIRouter , Depends , Cookie , Response , status , UploadFile , File
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db
from auth.auth import CurrentUser , RoleChecker 
from schemas.auth import AuthResponse , Login , Register ,Token  , RefreshResponse , RegisterSuperAdmin  , UpdatePassword , RegisterCsvResponse
from schemas.user import UserPublic 
from typing import Annotated , List  

from services import auth
from error.exceptions import BadRequestException
from models.Users import UserRole , User
from cache.User import UserCache

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)
allow_admins_only = RoleChecker([UserRole.ADMIN , UserRole.SUPER_ADMIN])
allow_super_admin_only = RoleChecker([UserRole.SUPER_ADMIN])
allow_all = RoleChecker([UserRole.STUDENT , UserRole.TEACHER , UserRole.COMPANY , UserRole.ADMIN , UserRole.SUPER_ADMIN])

@router.post(
    "/register-admin" , 
    response_model=UserPublic , 
    status_code=status.HTTP_201_CREATED,
    description="Register admin "
    )
async def register_admin_router(
    current_user: Annotated[User , Depends(allow_super_admin_only)],
    register: RegisterSuperAdmin ,
     db: AsyncSession = Depends(get_db)
     ):

    return await auth.registerAdminService(current_user , register , db)

@router.put(
    "/update-password" ,   
    status_code=status.HTTP_200_OK,
    response_model=UserPublic,
    description="Update password for current user"
    )
async def update_password(
    current_user: CurrentUser,
    update_password: UpdatePassword,
    db: AsyncSession = Depends(get_db)
    ):
    return await auth.updatePasswordService(current_user , update_password , db)






@router.post(
    "/register-super-admin" , 
    response_model=UserPublic , 
    status_code=status.HTTP_201_CREATED,
    description="Register super admin "
    )
async def register_super_admin_router(
    register: RegisterSuperAdmin ,
     db: AsyncSession = Depends(get_db)
     ):

    if register.role != UserRole.SUPER_ADMIN:
        raise BadRequestException("You are not authorized to register as super admin")

    return await auth.registerSuperAdminService(register , db)
    
@router.post(
    "/login" ,
    response_model=AuthResponse,
    description="Login any user "
        )
async def login(
    login: Login ,
    response: Response ,
    db: AsyncSession = Depends(get_db),
    ):
    return await auth.loginService(login , response , db)

@router.get(
    "/me" ,
    response_model=UserPublic,
    description="Get current user"
    )
async def me(current_user: CurrentUser , db: AsyncSession = Depends(get_db)):
    return current_user






@router.post(
    "/refresh" ,
    response_model=RefreshResponse,
    description="get new access token using refresh token"
    )
async def refresh_token(
    current_user: CurrentUser,
    response: Response,
    db: AsyncSession = Depends(get_db),
    refresh : Annotated[str | None , Cookie()] = None
    ):
    return await auth.refreshTokenService(response , db , refresh)
        

@router.post(
    "/logout",
    description="logout any user",
    status_code=status.HTTP_200_OK
    )
async def logout(
    response: Response,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
    ):
    response.delete_cookie("refresh")
    await UserCache.delete_user(current_user.id)
    return {"message": "Logged out successfully"}
    


    
    