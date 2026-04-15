from sqlalchemy.ext.asyncio import AsyncSession
from models.Session import SessionTypes , Session
from datetime import date as dt , datetime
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
    
    
from datetime import datetime


def has_datetime_conflict(
    start1: datetime,
    end1: datetime,
    start2: datetime,
    end2: datetime
) -> bool:
    """
    Returns True if two datetime intervals overlap.
    Endpoints touching exactly are NOT considered conflict.
    """
    if not start1 or not end1 or not start2 or not end2:
        raise ValueError("All datetimes must be provided")

    if start1 >= end1 or start2 >= end2:
        raise ValueError("Start date must be before end date")

    return start1 < end2 and start2 < end1