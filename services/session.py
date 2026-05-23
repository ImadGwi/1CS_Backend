from sqlalchemy import select,delete
from sqlalchemy.ext.asyncio import AsyncSession
from models.Session import Session, SessionTypes 
from auth.auth import CurrentUser 
from error.exceptions import NotFoundException , UnauthorizedException , ValidationException
from schemas.session import SessionCreate,SessionResponse,SessionUpdate
from models.Users import  Admin , UserRole
from models.Year import Year
from datetime import datetime,UTC,date


def same_year_validator(sessionStart: date, sessionEnd: date, year: Year):
    # Ensure all comparisons are aware
    return (sessionStart >= year.startDate and sessionEnd <= year.endDate)

async def createSession(
        session_obj: SessionCreate,
        current_user: CurrentUser,
        db: AsyncSession):

    # 1. Verify year exists
    result_year = await db.execute(select(Year).where(Year.id == session_obj.year_id))
    year = result_year.scalar_one_or_none()
    if not year:
        raise NotFoundException("Year doesn't exist")

    # 2. Session dates must fall within the university year bounds
    if not same_year_validator(
        sessionStart=session_obj.startDate,
        sessionEnd=session_obj.endDate,
        year=year
    ):
        raise ValidationException("Session must be within the university year bounds")

    # 3. ✅ NEW — Each session type must be unique per year (active OR expired)
    result_dup = await db.execute(
        select(Session).where(
            Session.year_id == session_obj.year_id,
            Session.sessionType == session_obj.sessionType
        )
    )
    existing = result_dup.scalar_one_or_none()
    if existing:
        raise ValidationException(
            f"A '{session_obj.sessionType}' session already exists for this year "
            f"(id={existing.id}, {existing.startDate} → {existing.endDate})"
        )

    # 4. Create
    newSession = Session(
        sessionType=session_obj.sessionType,
        startDate=session_obj.startDate,
        endDate=session_obj.endDate,
        year_id=session_obj.year_id
    )
    db.add(newSession)
    await db.commit()
    await db.refresh(newSession)
    return newSession


async def updateSession(
        id:int ,
        session_obj : SessionUpdate , 
        current : CurrentUser , 
        db : AsyncSession
):
    # result = await db.execute(select(Admin).where(Admin.id == current.id))

    # admin = result.scalar_one_or_none()

    # if not admin or admin.role != UserRole.ADMIN : 
    #     raise UnauthorizedException("the user should be Admin")
    
    result = await db.execute(select(Session).where(Session.id == id))
    session = result.scalar_one_or_none()
    if not session:
        raise NotFoundException(identifier=id , identifier_type="Session")

    update_data = session_obj.model_dump(exclude_none=True)
    for field , value in update_data.items() : 
        setattr(session , field , value)

    if session.endDate <= session.startDate:
        raise ValidationException("The updated endDate cannot be before the startDate")
    

    await db.commit()
    await db.refresh(session)
    return session 

async def giveSession(
        session_id : int , 
        current : CurrentUser , 
        db : AsyncSession
) -> SessionResponse :
    
    # result = await db.execute(select(Admin).where(Admin.id == current.id))

    # admin = result.scalar_one_or_none()

    # if not admin or admin.role != UserRole.ADMIN : 
    #     raise UnauthorizedException("the user should be Admin")
    
    result = await db.execute(select(Session).where(Session.id == session_id))
    session = result.scalar_one_or_none()
    
    if not session:
        raise NotFoundException(f"Session with ID {session_id} not found")
    
    return session
    
async def getSession_byType(
        session_type : SessionTypes , 
        current : CurrentUser , 
        db : AsyncSession
) -> SessionResponse :
    
    result = await db.execute(select(Session).where(Session.sessionType == session_type))
    session = result.scalar_one_or_none()
    
    if not session:
        raise NotFoundException(f"Session with type {session_type} not found")
    
    return session

async def get_active_sessions(current : CurrentUser , db: AsyncSession) -> list[SessionResponse] :
    
    # result = await db.execute(select(Admin).where(Admin.id == current.id))

    # admin = result.scalar_one_or_none()

    # if not admin or admin.role != UserRole.ADMIN : 
    #     raise UnauthorizedException("the user should be Admin")
    
    
    now = date.today()
    
    query = select(Session).where(
        Session.startDate <= now,
        Session.endDate >= now
    )
    
    result = await db.execute(query)
    sessions = result.scalars().all()
    if not sessions : 
        return []
    return sessions

async def cleanup_expired_sessions(db: AsyncSession):
    now = date.today()
    
    query = delete(Session).where(Session.endDate < now)
    await db.execute(query)
    await db.commit()



