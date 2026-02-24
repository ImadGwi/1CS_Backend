from fastapi import APIRouter , Depends , HTTPException , Cookie , Response , status 
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select , func
from db.database import get_db
from auth.auth import create_access_token , CurrentUser , hash_password , verify_password, verify_access_token
from models.Users import User
from schemas.auth import AuthResponse , Login , Register ,Token  , RefreshResponse
# from schemas.auth import UserPublic
from core.config import settings
from datetime import timedelta
from auth.auth import get_current_user
import logging 
from typing import Annotated
logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="",
    tags=["auth"]
)


# @router.post("/register" , response_model=UserPublic , status_code=status.HTTP_201_CREATED)
# async def register(register: Register , db: AsyncSession = Depends(get_db)):
#     query = select(User).where(User.username == register.username)
#     result = await db.execute(query)
#     user = result.scalar_one_or_none()
#     if user:
#         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST , detail="username is taken")

#     new_user = User(
#         username=register.username,
#         email=register.email,
#         password=hash_password(register.password),
#         role=register.role
#     )
#     db.add(new_user)
#     await db.commit()
#     await db.refresh(new_user)

#     return new_user
    
@router.post("/login" , response_model=AuthResponse)
async def login(
    # form_data: Annotated[OAuth2PasswordRequestForm, Depends()], # Use Form data for Swagger
    login: Login ,
    response: Response ,
    db: AsyncSession = Depends(get_db),
    ):
    query = select(User).where(User.username == login.username)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED , 
            detail="Incorrect username or password"
            )
    
    if not verify_password(login.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED , 
            detail="Incorrect username or password"
            )
    
    access_token_expires = timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    access_token = create_access_token(data = 
    {
        "sub": str(user.id),
        "role": user.role
    }, 
    expires_delta=access_token_expires)

    refresh_token_expires = timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    refresh_token = create_access_token(data = 
    {
        "sub": str(user.id),
        "role": user.role
    }, 
    expires_delta=refresh_token_expires)

    response.set_cookie(
    key="refresh",  
    value=refresh_token,
    httponly=True,
    secure=False,  # True in production (HTTPS)
    samesite="strict",
    max_age=60 * 60 * 24 * settings.REFRESH_TOKEN_EXPIRE_DAYS,
    path="/"
)
    return AuthResponse(
       token=Token(
        access_token=access_token,
        token_type="bearer"
       ),
        user=UserPublic(
            id=user.id,
            username=user.username,
            email=user.email,
            role=user.role,
            isOnline=True
        )
            
    )

# @router.get("/me" , response_model=UserPublic)
# async def me(current_user: CurrentUser , db: AsyncSession = Depends(get_db)):
#     logger.info(f"User {current_user.username} is logged in")
#     return current_user






@router.post("/refresh" , response_model=RefreshResponse)
async def refresh_token(
    response: Response,
    db: AsyncSession = Depends(get_db),
    refresh : Annotated[str | None , Cookie()] = None
):
    if not refresh:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Refresh token missing"
        )
    user_id = verify_access_token(refresh)


    query = select(User).where(User.id == int(user_id))
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="User not found"
        )
    
    access_token_expires = timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    access_token = create_access_token(data = 
    {
        "sub": str(user.id),
        "role": user.role
    }, 
    expires_delta=access_token_expires)

    return RefreshResponse(
        token=Token(
            access_token=access_token, 
            token_type="bearer"
            )
    )
        

@router.get("/logout")
async def logout(
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    response.delete_cookie("refresh")
    return {"message": "Logged out successfully"}
    


    
    


    
    