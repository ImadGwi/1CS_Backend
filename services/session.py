from sqlalchemy import select,delete
from sqlalchemy.ext.asyncio import AsyncSession
from models.Session import Session, SessionTypes
from auth.auth import CurrentUser 
from error.exceptions import NotFoundException , UnauthorizedException , ValidationException
from schemas.session import SessionCreate,SessionResponse,SessionUpdate
from models.Users import  Admin , UserRole
from models.Year import Year
from datetime import datetime,UTC,date
from services.group import auto_create_monome_groups_for_ungrouped_students


def same_year_validator(sessionStart: date, sessionEnd: date, year: Year):
    # Ensure all comparisons are aware
    return (sessionStart >= year.startDate and sessionEnd <= year.endDate)

def is_session_active_on(day: date, start_date: date, end_date: date) -> bool:
    return start_date <= day <= end_date


async def finalize_topic_selection_assignments(db: AsyncSession):
    from services.topic import randomAttachService, topAvgAttachService

    # First, try to assign topics using submitted hopes.
    await topAvgAttachService(db=db, includeAll=True)

    # Then assign any remaining unassigned groups randomly, without reusing themes.
    await randomAttachService(db=db, unique_topics_only=True)


async def closeSession(
        id: int,
        current: CurrentUser,
        db: AsyncSession
):
    result = await db.execute(select(Session).where(Session.id == id))
    session = result.scalar_one_or_none()
    if not session:
        raise NotFoundException(identifier=id, identifier_type="Session")

    today = date.today()
    was_team_formation_active = (
        session.sessionType == SessionTypes.TEAM_FORMATION
        and is_session_active_on(today, session.startDate, session.endDate)
    )
    was_topic_selection_active = (
        session.sessionType == SessionTypes.TOPIC_SELECTION
        and is_session_active_on(today, session.startDate, session.endDate)
    )

    closed_end_date = today.fromordinal(today.toordinal() - 1)

    if session.startDate < closed_end_date:
        session.endDate = closed_end_date
    else:
        session.startDate = today.fromordinal(today.toordinal() - 2)
        session.endDate = closed_end_date

    if was_team_formation_active:
        await auto_create_monome_groups_for_ungrouped_students(db)
    if was_topic_selection_active:
        await finalize_topic_selection_assignments(db)

    await db.commit()
    await db.refresh(session)
    return session

async def createSession(
        session_obj : SessionCreate ,
        current_user : CurrentUser ,
        db : AsyncSession):
    
    # result = await db.execute(select(Admin).where(Admin.id == current_user.id))

    # admin = result.scalar_one_or_none()

    # if not admin or admin.role != UserRole.ADMIN : 
    #     raise UnauthorizedException("the user should be Admin")
    
    result2 = await db.execute(select(Year).where(Year.id == session_obj.year_id))
    
    year = result2.scalar_one_or_none()

    if not year :
        raise NotFoundException("Year doesnt exist")

    if not same_year_validator(sessionStart= session_obj.startDate , sessionEnd= session_obj.endDate , year=year) :
        raise ValidationException("Session must be within the university year bounds")
    
    

    
    newSession = Session(
        sessionType = session_obj.sessionType ,
        startDate = session_obj.startDate ,
        endDate = session_obj.endDate , 
        year_id = session_obj.year_id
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

    today = date.today()
    was_team_formation_active = (
        session.sessionType == SessionTypes.TEAM_FORMATION
        and is_session_active_on(today, session.startDate, session.endDate)
    )
    was_topic_selection_active = (
        session.sessionType == SessionTypes.TOPIC_SELECTION
        and is_session_active_on(today, session.startDate, session.endDate)
    )

    update_data = session_obj.model_dump(exclude_none=True)
    for field , value in update_data.items() : 
        setattr(session , field , value)

    if session.endDate <= session.startDate:
        raise ValidationException("The updated endDate cannot be before the startDate")

    is_team_formation_closed = (
        session.sessionType == SessionTypes.TEAM_FORMATION
        and not is_session_active_on(today, session.startDate, session.endDate)
    )
    is_topic_selection_closed = (
        session.sessionType == SessionTypes.TOPIC_SELECTION
        and not is_session_active_on(today, session.startDate, session.endDate)
    )

    if was_team_formation_active and is_team_formation_closed:
        await auto_create_monome_groups_for_ungrouped_students(db)
    if was_topic_selection_active and is_topic_selection_closed:
        await finalize_topic_selection_assignments(db)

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
