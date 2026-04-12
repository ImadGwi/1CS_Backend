from fastapi import APIRouter , Depends , HTTPException , status
from sqlalchemy.ext.asyncio import AsyncSession
from models.Users import UserRole , User

from db.database import get_db
from services import statistic




router = APIRouter(
    prefix="/statistic" , 
    tags=["statistic"])

pass

