from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from models.specialty import Specialty
from models.Year import Year
from models.Users import Student
from models.Paginate import PaginationResult
from schemas.specialty import SpecialtyCreate, SpecialtyUpdate, SpecialtyStatistic, SpecialtyStatisticResponse
from error.exceptions import NotFoundException, BadRequestException

from utils.paginate import paginate

async def createSpecialtyService(body: SpecialtyCreate, db: AsyncSession):
    # Verify year exists
    year_result = await db.execute(select(Year).where(Year.id == body.yearId))
    if not year_result.scalar_one_or_none():
        raise NotFoundException(resource="Year")

    new_specialty = Specialty(**body.model_dump())
    db.add(new_specialty)
    await db.commit()
    await db.refresh(new_specialty)
    return new_specialty

async def getSpecialtyByIdService(specialtyId: int, db: AsyncSession):
    result = await db.execute(select(Specialty).where(Specialty.id == specialtyId))
    specialty = result.scalar_one_or_none()
    if not specialty:
        raise NotFoundException(resource="Specialty")
    count = await db.execute(select(func.count(Student.id)).where(Student.specialtyId == specialtyId))
    count = count.scalar_one_or_none()
    specialty.count = count
    return specialty

async def getAllSpecialtiesService(page: int, page_size: int, db: AsyncSession):
    query = select(Specialty)
    items, total = await paginate(db, query, page, page_size)
    for item in items:
        count = await db.execute(select(func.count(Student.id)).where(Student.specialtyId == item.id))
        count = count.scalar_one_or_none()
        item.count = count
    return PaginationResult(
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total // page_size + (1 if total % page_size else 0),
        items=items
    )

async def getSpecialtiesByYearService(yearId: int, page: int, page_size: int, db: AsyncSession):
    # Also verify year exists, optional but good
    query = select(Specialty).where(Specialty.yearId == yearId)
    items, total = await paginate(db, query, page, page_size)
    for item in items:
        count = await db.execute(select(func.count(Student.id)).where(Student.specialtyId == item.id))
        count = count.scalar_one_or_none()
        item.count = count
    return PaginationResult(
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total // page_size + (1 if total % page_size else 0),
        items=items
    )

async def updateSpecialtyService(specialtyId: int, body: SpecialtyUpdate, db: AsyncSession):
    specialty = await getSpecialtyByIdService(specialtyId, db)

    if body.yearId is not None and body.yearId != specialty.yearId:
        year_result = await db.execute(select(Year).where(Year.id == body.yearId))
        if not year_result.scalar_one_or_none():
            raise NotFoundException(resource="Year")

    update_data = body.model_dump(exclude_unset=True)
    if not update_data:
        raise BadRequestException(detail="No fields to update")

    for key, value in update_data.items():
        setattr(specialty, key, value)

    await db.commit()
    await db.refresh(specialty)
    return specialty

async def deleteSpecialtyService(specialtyId: int, db: AsyncSession):
    specialty = await getSpecialtyByIdService(specialtyId, db)
    await db.delete(specialty)
    await db.commit()
    return None


async def getSpecialtyCategoryService(db: AsyncSession):
    result = await db.execute(
        select(Student.specialtyId, func.count(Student.id).label("studentCount"))
        .group_by(Student.specialtyId)
    )
    
    rows = result.all()
    categories = [{"specialtyId": row.specialtyId, "studentCount": row.studentCount} for row in rows]
    total_students = sum(cat["studentCount"] for cat in categories)
    
    return {
        "studentCount": total_students,
        "categories": categories
    }