from sqlalchemy.ext.asyncio import AsyncSession
from models.Session import SessionTypes , Session
from datetime import date as dt
from sqlalchemy import select


async def is_current_session(type : SessionTypes , db : AsyncSession) -> bool :
    
    date = dt.today()
    seassion = await db.execute(select(Session).where(Session.sessionType == type))
    seassion = seassion.scalar_one_or_none()
    
    if not seassion :
        return False

    
    if seassion.startDate <= date <= seassion.endDate :
        return True
    else :
        return False    
    
    