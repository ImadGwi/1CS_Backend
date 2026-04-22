from routers.group import allow_teachers
from fastapi import APIRouter , Depends , HTTPException , status
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db
from models.Management import Management
from auth.auth import RoleChecker
from models.Users import UserRole ,User
from schemas.management import ManagementCreate , ManagementResponse , ManagementResponseFullJoin , UpdateProgress , AssignOtherManagers , UpdateStatus 
from typing import List
from services import management

router = APIRouter(prefix="/management" , tags=["management"])


allow_read = RoleChecker([UserRole.ADMIN , UserRole.TEACHER , UserRole.STUDENT])
allow_update = RoleChecker([UserRole.ADMIN , UserRole.TEACHER])
allow_teachers = RoleChecker([UserRole.TEACHER])


@router.get("/all",
    status_code=status.HTTP_200_OK,
    response_model=List[ManagementResponse],
    description="Get all managements"
    )
async def get_all_managements_router(
    # current_user = Depends(allow_read),
    db: AsyncSession = Depends(get_db),
):
    return await management.getAllManagementsService(db)

@router.get("/me" , response_model=List[ManagementResponse])
async def get_my_managements_router(
    current_user = Depends(allow_teachers),
    db: AsyncSession = Depends(get_db),
):
    return await management.getMyManagementsService(current_user , db)

@router.get("/{id}" ,
    response_model=ManagementResponseFullJoin ,
    description="Get all managements")
async def get_management_router(
    id: int ,
    db: AsyncSession = Depends(get_db), 
    # current_user: User = Depends(allow_read)
):
    return await management.getManagementService(id , db)

@router.patch("/{id}/progress" ,
    response_model=ManagementResponse,
    description="Update the progress of a management")
async def update_progress_router(
    id: int ,
    body: UpdateProgress,
    db: AsyncSession = Depends(get_db), 
    # current_user: User = Depends(allow_read)
):
    return await management.updateProgressService(id , body , db)
    
@router.patch("/{id}/status" ,
    response_model=ManagementResponse,
    description="Update the progress status of a management")
async def update_status_router(
    id: int ,
    body: UpdateStatus,
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(allow_update)
):
    return await management.updateStatusService(id , body , db , current_user)
    

# @router.get("/managements/{id}" , response_model=ManagementResponse)
# def get_management(id: int , db: AsyncSession = Depends(get_db)):
#     management = db.query(Management).filter(Management.id == id).first()
#     if not management:
#         raise HTTPException(status_code=404 , detail="Management not found")
#     return management

# @router.put("/managements/{id}" , response_model=ManagementResponse)
# def update_management(id: int , management: ManagementUpdate , db: AsyncSession = Depends(get_db)):
#     db_management = db.query(Management).filter(Management.id == id).first()
#     if not db_management:
#         raise HTTPException(status_code=404 , detail="Management not found")
#     for key , value in management.dict().items():
#         setattr(db_management , key , value)
#     db.commit()
#     db.refresh(db_management)
#     return db_management

@router.delete("/managements/{id}" , status_code=status.HTTP_204_NO_CONTENT)
async def delete_management(id: int , db: AsyncSession = Depends(get_db)):
   
   await management.deleteManagementService(id , db)