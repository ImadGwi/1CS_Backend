from sqlalchemy import select,delete,and_, update
from sqlalchemy.ext.asyncio import AsyncSession
from auth.auth import CurrentUser 
from error.exceptions import NotFoundException , UnauthorizedException , ValidationException
from schemas.year import YearCreate,YearResponse,YearModify
from models.Users import  Admin , UserRole, Student
from models.Year import Year
from datetime import   date
from models.Session import Session
from models.Group import Group
from models.Document import Document
from models.Management import Management
from models.Topic import Topic, TopicStatus
from models.JoinReq import JoinReq
from models.Annonce import Annonce
from models.Hope import Hope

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
    year = await db.execute(select(Year).where(Year.id == id))
    year = year.scalar_one_or_none()

    if not year:
        raise NotFoundException(resource="year", identifier=id)

    await db.execute(
        update(Topic).values(
            status=TopicStatus.PENDING,
            reservedGroup=None,
            actualGroupNumber=0,
        )
    )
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

    groups_result = await db.execute(select(Group.id))
    group_ids = groups_result.scalars().all()

    if group_ids:
        await db.execute(
            update(Student)
            .where(Student.groupId.in_(group_ids))
            .values(groupId=None)
        )

        await db.execute(
            update(Document)
            .where(Document.groupId.in_(group_ids))
            .values(groupId=None)
        )

        management_topic_ids = await db.execute(
            select(Management.topicId).where(Management.groupId.in_(group_ids))
        )
        management_topic_ids = list(set(management_topic_ids.scalars().all()))

        await db.execute(
            delete(Management).where(Management.groupId.in_(group_ids))
        )

        await db.execute(
            update(Topic)
            .where(Topic.reservedGroup.in_(group_ids))
            .values(
                reservedGroup=None,
                status=TopicStatus.PENDING,
                actualGroupNumber=0,
            )
        )

        if management_topic_ids:
            await db.execute(
                update(Topic)
                .where(Topic.id.in_(management_topic_ids))
                .values(
                    actualGroupNumber=0,
                    status=TopicStatus.PENDING,
                )
            )

        await db.execute(
            delete(JoinReq).where(JoinReq.groupId.in_(group_ids))
        )

        await db.execute(
            delete(Hope).where(Hope.groupId.in_(group_ids))
        )

        await db.execute(
            delete(Annonce).where(Annonce.groupId.in_(group_ids))
        )

        await db.execute(
            delete(Group).where(Group.id.in_(group_ids))
        )

    await db.execute(
        update(Topic).values(
            status=TopicStatus.PENDING,
            reservedGroup=None,
            actualGroupNumber=0,
        )
    )
    
    await db.commit()
    await db.refresh(year)
    return year
