from models import Student
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from models.Document import Document , DocumentType
from schemas.docuemnt import DocumentResponse , DocumentByType
from models.Users import User , UserRole , Student
from models.Group import Group
from models.Management import Management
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
            select(Group).options(selectinload(Group.students) , selectinload(Group.managements)).where(Group.id == body.groupId)
        )
        group = result.scalar_one_or_none()
        if not group:
            raise NotFoundException("Group")

        if current_user.role == UserRole.STUDENT:
            if not any(student.id == int(current_user.id) for student in group.students):
                raise UnauthorizedException("You are not a member of this group")
        elif current_user.role == UserRole.TEACHER:
            if not group.managements:
                raise UnauthorizedException("You are not a manager of this group")
            if group.managements.managerId != int(current_user.id):
                raise UnauthorizedException("You are not a manager of this group")
            
            
        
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


async def getDocumentByTypeService(
    body: DocumentByType,
    current_user: User,
    db: AsyncSession,
    ):
   
    query = select(Document)

    if current_user.role == UserRole.STUDENT:
        groupId = await db.execute(
            select(Student.groupId).where(Student.id == current_user.id)
        )
        groupId = groupId.scalar_one_or_none()
        if not groupId:
            raise NotFoundException("Group")
        query = query.where(Document.groupId == groupId)
    
    elif current_user.role == UserRole.TEACHER:

        groupsIds = await db.execute(
            select(Management.groupId).where(Management.managerId == current_user.id)
        )
        groupsIds = groupsIds.scalars().all()
        print(groupsIds)
        if not groupsIds:
            raise NotFoundException("Groups")
        query = query.where(Document.groupId.in_(groupsIds))

    if body.docType:
        query = query.where(Document.docType == body.docType)

    result = await db.execute(query)
    documents = result.scalars().all()

    return [DocumentResponse.model_validate(document) for document in documents]

        