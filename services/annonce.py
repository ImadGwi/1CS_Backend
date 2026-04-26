from models import UserRole
from sqlalchemy.ext.asyncio import AsyncSession
from models.Annonce import Annonce
from models.Group import Group
from models.Users import Teacher ,  Student
from models.Management import Management
from schemas.annonce import AnnonceCreate , AnnonceResponse
from sqlalchemy import select
from error.exceptions import NotFoundException , UnauthorizedException
from schemas.user import UserPublic 
from sqlalchemy.orm import selectinload

async def createAnnonceService(db: AsyncSession , annonce: AnnonceCreate , current_user: Teacher) -> AnnonceResponse:

    management = await db.execute(select(Management).where(Management.groupId == annonce.groupId ))
    management = management.scalar_one_or_none()
    if not management:
        raise NotFoundException("Management ")

#check if the send is manager or in other list
    user_id = int(current_user.id)

    if management.managerId != user_id and user_id not in management.otherManagers:
        raise UnauthorizedException("You are not authorized to create annonce")

    new_annonce = Annonce(
        title=annonce.title,
        content=annonce.content,
        senderId=user_id,
        groupId=annonce.groupId
    )
    db.add(new_annonce)
    await db.commit()
    await db.refresh(new_annonce)
    return new_annonce


async def getAnnonceService(db: AsyncSession , current_user: UserPublic) -> AnnonceResponse:

    if current_user.role == UserRole.TEACHER:
        
        annonces = await db.execute(select(Annonce).where(Annonce.senderId == int(current_user.id)))
        annonces = annonces.scalars().all()
        return annonces
    
    elif current_user.role == UserRole.STUDENT:

        groupId  =await db.execute(select(Group.id).where(Group.students.any(Student.id == int(current_user.id))))
        groupId = groupId.scalar_one_or_none()
        if not groupId:
            raise NotFoundException("Group not found")
        annonces = await db.execute(select(Annonce).where(Annonce.groupId == groupId))
        annonces = annonces.scalars().all()
        return annonces
    
        
    


    