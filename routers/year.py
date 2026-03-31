from fastapi import APIRouter, Depends , status 

from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db

from models.Year import Year
from auth.auth import CurrentUser , RoleChecker ,UserRole

from schemas.year import YearCreate,YearModify,YearResponse
from services.year import allYears,removeYear,modifyYear,myUnivYear,openUnivYear

router = APIRouter(
    tags=["year"],
    prefix="/years",
)
allow_admin = RoleChecker([UserRole.ADMIN])
allow_read = RoleChecker([UserRole.ADMIN , UserRole.TEACHER , UserRole.STUDENT])

@router.get("" , 
            status_code=status.HTTP_200_OK ,
            description="Get all Years" , 
            response_model=list[YearResponse])

async def getAllYears(
current_user = Depends(allow_read),
db : AsyncSession = Depends(get_db)
): 
    return await allYears(current_user=current_user , db=db)

@router.get("/ongoing" , 
            status_code=status.HTTP_200_OK ,
            description="Get this year" , 
            response_model=YearResponse)

async def getMyYear(
current_user = Depends(allow_read),
db : AsyncSession = Depends(get_db)
): 
    return await myUnivYear(current_user=current_user , db=db)

@router.post("/create" , 
            status_code=status.HTTP_200_OK ,
            description="create year" , 
            response_model=YearResponse)

async def createYear(
    data: YearCreate,
current_user = Depends(allow_admin),
db : AsyncSession = Depends(get_db)
): 
    return await openUnivYear(data= data ,current_user=current_user , db=db)

@router.patch("/modify" , 
            status_code=status.HTTP_200_OK ,
            description="modify year" , 
            response_model=YearResponse)

async def updateYear(
    data: YearModify,
current_user = Depends(allow_admin),
db : AsyncSession = Depends(get_db)
): 
    return await modifyYear(data= data ,current_user=current_user , db=db)

@router.delete("/{id}/delete" , 
            status_code=status.HTTP_200_OK ,
            description="delete year" )

async def deleteYear(
    id : int ,
current_user = Depends(allow_admin),
db : AsyncSession = Depends(get_db)
): 
    return await removeYear(id= id ,current_user=current_user , db=db)
