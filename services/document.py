from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from models.Document import Document
from schemas.docuemnt import DocumentResponse
from models.Users import User
from models.Group import Group
from models.Paginate import PaginationResult
from error.exceptions import NotFoundException, UnauthorizedException
from utils.paginate import paginate

async def createDocumentService(
    body: DocumentResponse,
    current_user: User,
    db: AsyncSession,
    ):
    if body.groupId:
        result = await db.execute(
            select(Group).options(selectinload(Group.students)).where(Group.id == body.groupId)
        )
        group = result.scalar_one_or_none()
        if not group:
            raise NotFoundException("Group")
        
        if not any(student.id == current_user.id for student in group.students):
            raise UnauthorizedException("You are not a member of this group")
            
        
    newDocument = Document(
            title=body.title,
            content=body.content,
            docType=body.docType,
            url=body.url,
            extension=body.extension,
            senderId=(current_user.id),
            receiverId=(body.receiverId),
            groupId=(body.groupId),
        )
    db.add(newDocument)
    await db.commit()
    await db.refresh(newDocument)
    print(newDocument.__dict__)
    return DocumentResponse.model_validate(newDocument)



async def getDocumentByIdService(
    documentId: int,
    current_user: User,
    db: AsyncSession,
    ):
    result = await db.execute(
        select(Document).where(Document.id == documentId)
    )
    document = result.scalar_one_or_none()
    if not document:
        raise NotFoundException("Document")
    return DocumentResponse.model_validate(document)


async def getDocumentByGroupIdService(
    groupId: int,
    page: int,
    page_size: int,
    current_user: User,
    db: AsyncSession,
    ):

    if groupId:
        result = await db.execute(
            select(Group).options(selectinload(Group.students)).where(Group.id == groupId)
        )
        group = result.scalar_one_or_none()
        if not group:
            raise NotFoundException("Group")
        
        if not any(student.id == current_user.id for student in group.students):
            raise UnauthorizedException("You are not a member of this group")
            
    
    query = select(Document).where(Document.groupId == groupId).order_by(Document.createdAt.desc())
    
    documents , total  = await paginate(db , query , page , page_size)
    return PaginationResult(
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total // page_size + (1 if total % page_size else 0),
        items=documents
    )