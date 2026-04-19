from sqlalchemy import select,delete,and_
from sqlalchemy.ext.asyncio import AsyncSession
from auth.auth import CurrentUser 
from error.exceptions import NotFoundException , UnauthorizedException , ValidationException
from schemas.year import YearCreate,YearResponse,YearModify
from models.Users import  Admin , UserRole
from models.Year import Year
from datetime import   date
from models.Session import Session

async def openUnivYear(
        data : YearCreate,
        db : AsyncSession
) -> YearResponse:
    
    overlap_result = await db.execute(
        select(Year).where(
            and_(
                Year.startDate < data.endDate,
                Year.endDate > data.startDate,
            )
        )
    )
    overlapping_year = overlap_result.scalar_one_or_none()

    if overlapping_year:
        raise ValidationException(
            f"This year overlaps with an existing year "
        )
    new_year = Year(
        startDate=data.startDate,
        endDate=data.endDate,
        maxGroupNumber=data.maxGroupNumber,
        isStartUpAllowed=data.isStartUpAllowed,
        maxStartUpNumber=data.maxStartUpNumber,
    )
    db.add(new_year)
    await db.commit()
    await db.refresh(new_year)
    return new_year

async def myUnivYear(
        db : AsyncSession
) -> YearResponse: 
    now = date.today()

    my_year = await db.execute(
        select(Year).where(
            and_(
                now >= Year.startDate ,
                now < Year.endDate
            )
        )
    )

    return my_year.scalar_one_or_none()

async def removeYear(
        id : int,
        db : AsyncSession
) -> YearResponse:
    
    await db.execute(delete(Year).where(Year.id == id))
    await db.commit()

async def allYears(
        
        db : AsyncSession     
)-> list[YearResponse]:
    
    result = await db.execute(select(Year))
    return result.scalars().all()

async def modifyYear(
        data : YearModify,
        db : AsyncSession     
) -> YearResponse: 
    
    result = await db.execute(select(Year).where(Year.id == data.id))
    year_data = result.scalar_one_or_none()


    if not year_data : 
        raise NotFoundException(resource="year" , identifier=id)
    
    if data.endDate <= data.startDate:
        raise ValidationException("The updated endDate cannot be before the startDate")
    
    updated_model = data.model_dump(exclude_none=True)
    for field,value in updated_model.items():
        setattr(year_data , field, value)
    await db.commit()
    await db.refresh(year_data)
    return year_data 
    

async def closeYear(
        id : int,
        db : AsyncSession
) -> YearResponse: 
    
    year = await db.execute(select(Year).where(Year.id == id))

    year = year.scalar_one_or_none()

    if not year :
        raise NotFoundException(resource="year" , identifier=id)
    
    year.endDate = date.today()

    sessions = await db.execute(select(Session).where(Session.year_id == id))
    sessions = sessions.scalars().all()

    for session in sessions:
        #delete all session
        await db.execute(delete(Session).where(Session.id == session.id))
    
    await db.commit()
    await db.refresh(year)
    
    