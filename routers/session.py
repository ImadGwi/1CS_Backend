from fastapi import APIRouter, Depends , status 

from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db

from models.Session import Session,SessionTypes
from auth.auth import CurrentUser , RoleChecker ,UserRole

from schemas.session import SessionCreate,SessionResponse,SessionUpdate 
from services.session import giveSession,createSession,updateSession,get_active_sessions,cleanup_expired_sessions,closeSession

router = APIRouter(
    tags=["session"],
    prefix="/session",
)
allow_admin = RoleChecker([UserRole.ADMIN])
allow_read = RoleChecker([UserRole.ADMIN , UserRole.TEACHER , UserRole.STUDENT])

@router.get("" , 
    status_code=status.HTTP_200_OK ,
    description="Get all Sessions" , 
    response_model=list[SessionResponse])

async def get_all_sessions(
    current_user = Depends(allow_read),
    db : AsyncSession = Depends(get_db)
): 
    return await get_active_sessions(current=current_user , db=db)

@router.get("/{id}" , 
    status_code=status.HTTP_200_OK ,
    description="Get single Session" , 
    response_model=SessionResponse)

async def get_session(
    id : int ,
    current_user = Depends(allow_read),
    db : AsyncSession = Depends(get_db)
): 
    return await giveSession(session_id=id,current=current_user , db=db)

@router.post("/create" , 
    status_code=status.HTTP_201_CREATED ,
    description="create Session" , 
    response_model=SessionResponse)

async def create_session(
    data : SessionCreate ,
    current_user = Depends(allow_admin),
    db : AsyncSession = Depends(get_db)
): 
    await cleanup_expired_sessions(db=db)
    return await createSession(session_obj=data,
        current_user=current_user , 
        db=db)

@router.patch("/update/{id}" , 
    status_code=status.HTTP_202_ACCEPTED ,
    description="update Session" , 
    response_model=SessionResponse)

async def update_session(
    id : int ,
    data : SessionUpdate ,
    current_user = Depends(allow_admin),
    db : AsyncSession = Depends(get_db)
): 
    return await updateSession(id=id , 
                    session_obj=data , 
                   current=current_user , 
                   db=db)

@router.patch("/close/{id}" ,
    status_code=status.HTTP_202_ACCEPTED ,
    description="close Session" ,
    response_model=SessionResponse)
async def close_session(
    id : int ,
    current_user = Depends(allow_admin),
    db : AsyncSession = Depends(get_db)
):
    return await closeSession(id=id,
                   current=current_user,
                   db=db)
