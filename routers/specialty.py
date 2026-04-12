from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db

from models.Users import UserRole
from models.Paginate import PaginationResult
from auth.auth import RoleChecker

from schemas.specialty import SpecialtyCreate, SpecialtyUpdate, SpecialtyResponse, SpecialtyStatistic, SpecialtyStatisticResponse
from services import specialty


router = APIRouter(
    prefix="/specialty",
    tags=["specialty"]
)

allow_create_update_delete = RoleChecker([UserRole.ADMIN])
allow_read = RoleChecker([UserRole.STUDENT, UserRole.TEACHER, UserRole.ADMIN, UserRole.COMPANY])

@router.post("",
    status_code=status.HTTP_201_CREATED,
    response_model=SpecialtyResponse,
    description="Create a new specialty. Only Admin can do this."
)
async def create_specialty_router(
    body: SpecialtyCreate,
    # current_user=Depends(allow_create_update_delete),
    db: AsyncSession = Depends(get_db),
):
    return await specialty.createSpecialtyService(body, db)


@router.get("/all",
    status_code=status.HTTP_200_OK,
    response_model=PaginationResult[SpecialtyResponse],
    description="Get all specialties with pagination"
)
async def get_all_specialties_router(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1),
    # current_user=Depends(allow_read),
    db: AsyncSession = Depends(get_db),
):
    return await specialty.getAllSpecialtiesService(page, page_size, db)


@router.get("/year/{yearId}",
    status_code=status.HTTP_200_OK,
    response_model=PaginationResult[SpecialtyResponse],
    description="Get specialties for a specific year"
)
async def get_specialties_by_year_router(
    yearId: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1),
    # current_user=Depends(allow_read),
    db: AsyncSession = Depends(get_db),
):
    return await specialty.getSpecialtiesByYearService(yearId, page, page_size, db)




@router.get(
    "/category" ,
    status_code=status.HTTP_200_OK,
    response_model=SpecialtyStatisticResponse,
    description="Get the number of students in each specialty"
)
async def get_student_specialty_statistic(
    db: AsyncSession = Depends(get_db),
    # current_user: User = Depends(allow_read)
):
    return await specialty.getSpecialtyCategoryService(db)


@router.get("/{specialtyId}",
    status_code=status.HTTP_200_OK,
    response_model=SpecialtyResponse,
    description="Get a specialty by its ID"
)
async def get_specialty_by_id_router(
    specialtyId: int,
    # current_user=Depends(allow_read),
    db: AsyncSession = Depends(get_db),
):
    return await specialty.getSpecialtyByIdService(specialtyId, db)


@router.patch("/{specialtyId}",
    status_code=status.HTTP_200_OK,
    response_model=SpecialtyResponse,
    description="Update a specialty. Only Admin can do this."
)
async def update_specialty_router(
    specialtyId: int,
    body: SpecialtyUpdate,
    # current_user=Depends(allow_create_update_delete),
    db: AsyncSession = Depends(get_db),
):
    return await specialty.updateSpecialtyService(specialtyId, body, db)


@router.delete("/{specialtyId}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="Delete a specialty. Only Admin can do this."
)
async def delete_specialty_router(
    specialtyId: int,
    # current_user=Depends(allow_create_update_delete),
    db: AsyncSession = Depends(get_db),
):
    return await specialty.deleteSpecialtyService(specialtyId, db)
