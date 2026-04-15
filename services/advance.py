
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from typing import List

from schemas.advance import AdvanceCreate , AdvanceUpdate , AdvanceResponse , AdvanceFullJoin
from models.Advance import Advance
from utils.session import is_current_session
from error.exceptions import BadRequestException , UnauthorizedException ,NotFoundException

from utils.paginate import paginate 
from models.Paginate import PaginationResult
from services.management import getManagementService

from utils.paginate import paginate 
from models.Paginate import PaginationResult


async def createAdvanceService(advance: AdvanceCreate
    , db: AsyncSession
    ) -> AdvanceResponse:

    management = await getManagementService(advance.managementId , db)

    new_advance = Advance(**advance.model_dump())

    db.add(new_advance)
    await db.commit()
    await db.refresh(new_advance)

    return new_advance
    


async def getAdvanceService(db: AsyncSession
    , id: int
    , fullJoin: bool = False
    ) -> AdvanceResponse | AdvanceFullJoin:
    
    query = select(Advance).where(Advance.id == id)
    if fullJoin:
        query = query.options(selectinload(Advance.management))
    result = await db.execute(query)
    advance = result.scalar_one_or_none()
    if not advance:
        raise NotFoundException("Advance")
    if fullJoin:
        return AdvanceFullJoin.model_validate(advance)
    return AdvanceResponse.model_validate(advance)
    
async def updateAdvanceService(db: AsyncSession
    , id: int
    , body: AdvanceUpdate
    ) -> AdvanceResponse:
    
    result = await db.execute(select(Advance).where(Advance.id == id))
    advance = result.scalar_one_or_none()
    if not advance:
        raise NotFoundException("Advance")
        

    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(advance, key, value)

    
    await db.commit()
    await db.refresh(advance)
    
    return AdvanceResponse.model_validate(advance)
    

async def deleteAdvanceService(db: AsyncSession
    , id: int
    ) :
    
    result = await db.execute(select(Advance).where(Advance.id == id))
    advance = result.scalar_one_or_none()
    if not advance:
        raise NotFoundException("Advance")
    await db.delete(advance)
    await db.commit()


async def getAllAdvancesService(db: AsyncSession
    , fullJoin: bool = False
    , page: int = 1
    , limit: int = 10
    ) -> PaginationResult[AdvanceResponse | AdvanceFullJoin]:
    
    query = select(Advance)
    if fullJoin:
        query = query.options(selectinload(Advance.management))
    
    items , total = await paginate(db , query , page , limit )

    return PaginationResult(
        page=page,
        page_size=limit,
        total=total,
        total_pages=total // limit + (1 if total % limit > 0 else 0),
        items=items
    )