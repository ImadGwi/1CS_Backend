from fastapi import APIRouter, Depends , status 

from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db


from models.Users import User , UserRole
from auth.auth import RoleChecker

from schemas.hope import HopeCreate, HopeUpdate, HopeResponse
from services import hope

allow_students = RoleChecker([UserRole.STUDENT])

router = APIRouter(
    prefix="/hope",
    tags=["hope"]
)

@router.post("/create",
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

