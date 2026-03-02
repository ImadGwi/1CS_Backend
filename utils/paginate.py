from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import TypeVar, Type, Optional, List
from pydantic import BaseModel

T = TypeVar('T')


async def paginate(
    db: AsyncSession,
    query,  # Pass the query object directly
    page: int,
    page_size: int
) -> tuple[List[T], int]:
    """
    Generic async pagination
    Returns: (items, total_count)
    """
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    # Apply pagination
    offset = (page - 1) * page_size
    paginated_query = query.offset(offset).limit(page_size)
    
    result = await db.execute(paginated_query)
    items = result.scalars().all()
    
    return items, total or 0
