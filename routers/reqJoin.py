from fastapi import APIRouter, Depends , status 

from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db

from models.Users import User , UserRole
from auth.auth import RoleChecker

from schemas.reqJoin import sendReq
from services import reqJoin

from error.exceptions import NotFoundException

allow_students = RoleChecker([UserRole.STUDENT])

router = APIRouter(
    prefix="/request",
    tags=["request"]
)

@router.post("/send", status_code=status.HTTP_201_CREATED, description="Send a request (join a / invite to) group")
async def send_request_router(
    body: sendReq,
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):

    

    return await reqJoin.sendRequestService(body , current_user , db)

@router.get("/reject/{reqId}" , status_code=status.HTTP_200_OK, description="Reject a request")
async def reject_request_router(
    reqId: int,
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await reqJoin.rejectRequestJoinService(reqId , current_user , db)


@router.get("/accept/{reqId}" , status_code=status.HTTP_200_OK, description="Accept a request")
async def accept_request_router(
    reqId: int,
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await reqJoin.acceptRequestJoinService(reqId , current_user , db)

@router.get("/group" , status_code=status.HTTP_200_OK, description="List all pending invitations/requests to own group")
async def list_group_requests_router(
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await reqJoin.listGroupRequestsService(current_user , db)


@router.get("/pending" ,
            status_code=status.HTTP_200_OK, 
            description="List all pending invite requests sent to current student")
async def get_pending_invites_router(
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await reqJoin.getPendingInvitesService(current_user , db)

@router.get("/received" , status_code=status.HTTP_200_OK, description="List all pending requests received by current student")
async def get_received_requests_router(
    current_user = Depends(allow_students),
    db: AsyncSession = Depends(get_db),
    ):
    return await reqJoin.getReceivedRequestsService(current_user , db)
