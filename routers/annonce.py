from fastapi import APIRouter , Depends , HTTPException , status
from schemas.annonce import AnnonceCreate , AnnonceResponse 
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db
from auth.auth import RoleChecker
from models.Users import Teacher , UserRole
from services.annonce import createAnnonceService , getAnnonceService
from typing import List

router = APIRouter(
    prefix="/annonces",
    tags=["annonces"]
)

allow_create = RoleChecker([UserRole.TEACHER])
allow_read = RoleChecker([UserRole.TEACHER , UserRole.STUDENT])

@router.post("" ,
 response_model=AnnonceResponse,
 status_code=status.HTTP_201_CREATED
 )
async def create_annonce(
    annonce: AnnonceCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(allow_create)
):

    return await createAnnonceService(db , annonce , current_user)

@router.get("" , 
response_model=List[AnnonceResponse],
status_code=status.HTTP_200_OK
)
async def get_annonce(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(allow_read)
):
    return await getAnnonceService(db , current_user)
