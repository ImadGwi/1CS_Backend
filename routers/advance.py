from fastapi import APIRouter , Depends , HTTPException , status , Response , Query 
from sqlalchemy.ext.asyncio import AsyncSession
from auth.auth import RoleChecker

from typing import Optional , Annotated ,List
from schemas.advance import AdvanceCreate , AdvanceUpdate , AdvanceResponse , AdvanceFullJoin
from models.Users import UserRole , User
from services.advance import createAdvanceService , getAdvanceService , updateAdvanceService , deleteAdvanceService , getAllAdvancesService
from services import advance
from models.Paginate import PaginationResult


from db.database import get_db


router = APIRouter(
    prefix="/advance",
    tags=["Advance"]
)

allow_create = RoleChecker([ UserRole.TEACHER])
allow_read = RoleChecker([ UserRole.TEACHER , UserRole.STUDENT , UserRole.ADMIN])
allow_update = RoleChecker([ UserRole.TEACHER , UserRole.ADMIN])
allow_delete = RoleChecker([ UserRole.TEACHER])


@router.post("" ,
    status_code=status.HTTP_201_CREATED ,
    response_model=AdvanceResponse,
    description="""
    Create a new advance
    if no docs Url make it null(dont send it on body) \n 
    when make a meet teacher fill formule on frontend -> make as pdf -> upload pdf in upload flow -> 
    make id in body 
    """
    )
async def create_advance(
    body: AdvanceCreate ,
    # current_user: User = Depends(allow_create),
    db: AsyncSession = Depends(get_db)
):
    return await advance.createAdvanceService( body , db)


@router.get("/all" ,
    response_model=PaginationResult[AdvanceResponse | AdvanceFullJoin],
    description="""
    Get all advances
    if fullJoin is true return the management and the document
    """
    )
async def get_all_advances(
    fullJoin: Annotated[bool , Query()] = False ,
    # current_user: User = Depends(allow_read),
    db: AsyncSession = Depends(get_db)
):
    return await advance.getAllAdvancesService(db , fullJoin)

@router.get("/{id}" ,
    response_model=AdvanceResponse | AdvanceFullJoin,
    description="""
    Get an advance by id
    if fullJoin is true return the management and the document
    """
    )
async def get_advance(
    id: int ,
    fullJoin: Annotated[bool , Query()] = False ,
    # current_user: User = Depends(allow_read),
    db: AsyncSession = Depends(get_db)
):
    return await advance.getAdvanceService(db , id , fullJoin)


@router.put("/{id}" , response_model=AdvanceResponse)
async def update_advance(
    id: int ,
    body: AdvanceUpdate ,
    # current_user: User = Depends(allow_update),
    db: AsyncSession = Depends(get_db)
):
    return await advance.updateAdvanceService(db , id , body)


@router.delete("/{id}" ,
    status_code=status.HTTP_204_NO_CONTENT ,
)
async def delete_advance(
    id: int ,
    # current_user: User = Depends(allow_delete),
    db: AsyncSession = Depends(get_db)
):
    return await advance.deleteAdvanceService(db , id)