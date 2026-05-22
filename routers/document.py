from fastapi import APIRouter , Depends , status , Query

from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db

from typing import List , Annotated

from schemas.docuemnt import DocumentResponse , DocumentCreate , DocumentByType
from models.Paginate import PaginationResult

from auth.auth import CurrentUser , RoleChecker
from models.Users import UserRole

from services import document

router = APIRouter(
    tags=["document"],
    prefix="/document",
)

allow_students_teacher = RoleChecker([UserRole.STUDENT , UserRole.TEACHER])

@router.post("",
    status_code=status.HTTP_201_CREATED, 
    # response_model=DocumentResponse,
    description="Create a new document"
    )
async def create_document_router(
    body: DocumentCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    return await document.createDocumentService(body , current_user , db)

@router.get("/{documentId}" ,
    status_code=status.HTTP_200_OK, 
    response_model=DocumentResponse,
    description="Get a document"
    )
async def get_document_by_id_router(
    documentId: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    return await document.getDocumentByIdService(documentId , current_user , db)


@router.get("/group/{groupId}" ,
    status_code=status.HTTP_200_OK, 
    response_model=PaginationResult[DocumentResponse],
    description="Get all documents of a group must be a membre sorted with creation date"
    )
async def get_document_by_group_id_router(
    groupId: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=1000),
    current_user: Annotated[CurrentUser , Depends(allow_students_teacher)] = None,
    db: AsyncSession = Depends(get_db),
):
    return await document.getDocumentByGroupIdService(groupId ,page , page_size , current_user , db)


@router.post("/type" ,
    status_code=status.HTTP_200_OK, 
    response_model=List[DocumentResponse],
    description="Get all documents of all group managed by that prof or all documents of a specific type"
    )
async def get_document_by_type_router(
    body: DocumentByType,
    current_user: Annotated[CurrentUser , Depends(allow_students_teacher)] = None,
    db: AsyncSession = Depends(get_db),
):
    return await document.getDocumentByTypeService(body , current_user , db)