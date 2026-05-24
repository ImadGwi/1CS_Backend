from fastapi import HTTPException , status , Depends , WebSocket
from starlette.requests import HTTPConnection
from fastapi.security import OAuth2PasswordBearer

from typing import Annotated , List
import jwt
from pwdlib import PasswordHash
import secrets
import string

from datetime import datetime , timedelta
from datetime import UTC
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.config import settings
from db.database import get_db
from models.Users import User , UserRole, Student, Teacher, Admin, SuperAdmin, Company
from cache.User import UserCache

from error.exceptions import UnauthorizedException  , NotFoundException , InvalidCredentialsException


password_hash = PasswordHash.recommended()
oauth2_schema = OAuth2PasswordBearer(tokenUrl="api/auth/login")



def hash_password(password: str) -> str:
    return password_hash.hash(password)



def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)



def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update(
        {
            "exp": expire , 
            "created_at": datetime.now(UTC).isoformat()
        }
    )
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.SECRET_KEY.get_secret_value(), 
        algorithm=settings.ALGORITHM
    )
    
    return encoded_jwt


def verify_access_token(token: str):
    try:
        # options={"verify_exp": True} is default, no need to pass explicit options unless necessary
        payload = jwt.decode(token, settings.SECRET_KEY.get_secret_value(), algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise InvalidCredentialsException(
                detail="Invalid authentication credentials",
            )
        return user_id
    except jwt.PyJWTError:
        raise InvalidCredentialsException(
            detail="Invalid authentication credentials",
        )
def generate_random_password(length: int = 12) -> str:
    password = []

    for _ in range(length):
        r = secrets.randbelow(100)

        if r < 70: 
            char = secrets.choice(string.ascii_letters)

        elif r < 95:  
            char = secrets.choice(string.digits)

        else:  
            char = secrets.choice(string.punctuation)

        password.append(char)

    return ''.join(password)

from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
security = HTTPBearer()

async def get_current_user(
    # token:Annotated[str, Depends(oauth2_schema)],
    db: Annotated[AsyncSession, Depends(get_db)] ,
    credentials: HTTPAuthorizationCredentials = Depends(security),

    ) -> User :
    token = credentials.credentials
    # print(token)
    
    user_id = verify_access_token(token)

    if user_id is None:
        raise UnauthorizedException(
            detail="Invalid authentication credentials",
        )
    try:
        user_id_int = int(user_id)
    except ValueError:
        raise InvalidCredentialsException(
            detail="Invalid authentication credentials",
        )
    
    # 1) Try cache
    cached_user = await UserCache.get_user(user_id)
    if cached_user:
        cached_user.id = int(cached_user.id)
        return cached_user


    # 2. If not in cache, query database
    query = select(User).where(User.id == user_id_int)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if user is None:
        raise NotFoundException(resource="User")
    
    user.id = int(user.id)
    await UserCache.set_user(user)
    return user

# CurrentUser = Annotated[User, Depends(get_current_user)]
async def get_current_user2(db: AsyncSession = Depends(get_db)):
    """
    Returns a mock user for testing purposes.
    In production, this should use a real token-based authentication system.
    """
    # For testing: return a mock user
    return User(
        id=1,
        email="user@exmple.com",
        fullName="Test User",
        role=UserRole.SUPER_ADMIN,
        isActive=True,
        createdAt=datetime.now(UTC),
        updatedAt=datetime.now(UTC),
        birthDate=datetime.now(UTC)
    )

CurrentUser = Annotated[User, Depends(get_current_user)]
CurrentUser2 = Annotated[User, Depends(get_current_user2)]



async def get_current_user_ws(
    websocket: WebSocket,
    db: AsyncSession
) -> User | None:
    token = None

    # 1️⃣ Try query params (recommended for WS)
    token = websocket.query_params.get("token")

    # 2️⃣ Try cookies will not workf
    if not token:
        token = websocket.cookies.get("token") or websocket.cookies.get("refresh")

    # 3️⃣ Try headers (only works if client sets them manually)
    if not token:
        auth_header = websocket.headers.get("authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

    if not token:
        return None

    user_id = verify_access_token(token)
    if not user_id:
        return None

    try:
        user_id = int(user_id)
    except ValueError:
        return None

    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


class RoleChecker:
    def __init__(self, allowed_roles: List[UserRole]):
        self.allowed_roles = allowed_roles
    def __call__(self, current_user: CurrentUser):
        # Check if the user's role is in the list of allowed roles
        if current_user.role not in self.allowed_roles:
            raise UnauthorizedException(
                detail=f"You do not have the necessary permissions to perform this action, need to be on of this roles : { ' ,'.join(self.allowed_roles)} ."
            )
        return current_user