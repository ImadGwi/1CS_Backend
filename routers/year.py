from fastapi import APIRouter, Depends , status 

from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db

from models.Year import Year
from auth.auth import CurrentUser , RoleChecker ,UserRole

from schemas.year import YearCreate,YearModify,YearResponse
from services.year import allYears,removeYear,modifyYear,myUnivYear,openUnivYear , closeYear

router = APIRouter(
    tags=["year"],
    prefix="/year",
)
allow_admin = RoleChecker([UserRole.ADMIN])
allow_read = RoleChecker([UserRole.ADMIN , UserRole.TEACHER , UserRole.STUDENT])

@router.get("" , 
    status_code=status.HTTP_200_OK ,
    description="Get all Years" , 
    response_model=list[YearResponse])

async def get_all_years(
    current_user = Depends(allow_read),
    db : AsyncSession = Depends(get_db)
): 
    return await allYears(db=db)

@router.get("/ongoing" , 
    status_code=status.HTTP_200_OK ,
    description="Get this year" , 
    response_model=YearResponse)

async def get_my_year(
    current_user = Depends(allow_read),
    db : AsyncSession = Depends(get_db)
): 
    return await myUnivYear( db=db)

@router.post("/create" , 
    status_code=status.HTTP_200_OK ,
    description="create year" , 
    response_model=YearResponse)

async def create_year(
    data: YearCreate,
    current_user = Depends(allow_admin),
    db : AsyncSession = Depends(get_db)
): 
    return await openUnivYear(data= data , db=db)

@router.patch("/modify" , 
    status_code=status.HTTP_200_OK ,
    description="modify year" , 
    response_model=YearResponse)

async def update_year(
    data: YearModify,
    current_user = Depends(allow_admin),
    db : AsyncSession = Depends(get_db)
): 
    return await modifyYear(data= data , db=db)

@router.delete("/delete" , 
    status_code=status.HTTP_200_OK ,
    description="delete year" )

async def delete_year(
    year  : YearModify ,
    current_user = Depends(allow_admin),
    db : AsyncSession = Depends(get_db)
): 
    return await removeYear(id= year.id , db=db)



@router.delete("/{id}/close-year" , 
    status_code=status.HTTP_200_OK ,
    description="close year" )

async def close_year(
    id : int,
    current_user = Depends(allow_admin),
    db : AsyncSession = Depends(get_db)
): 
    return await closeYear(id= id , db=db)
