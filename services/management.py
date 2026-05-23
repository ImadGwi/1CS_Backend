from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession


from error.exceptions import NotFoundException, UnauthorizedException, BadRequestException
from utils.paginate import paginate

from models.Management import Management , ProgressStatus
from models.Topic import Topic
from models.Users import UserRole , User
from schemas.management import  ManagementResponseFullJoin , ManagementResponse , UpdateProgress , UpdateStatus
from services.notification import createNotificationService
from schemas.notifications import NotificationCreate
from models.Notifications import NotificationType
async def getManagementService(id: int , db: AsyncSession ):
    
    management = await db.execute(select(Management).where(Management.id == id)\
        .options(selectinload(Management.group) ,
        selectinload(Management.topic).selectinload(Topic.tags) ,
        selectinload(Management.topic).selectinload(Topic.owner) ,
        selectinload(Management.teacher)))
    management = management.scalar_one_or_none()
    if not management:
        raise NotFoundException("Management")

    return ManagementResponseFullJoin.model_validate(management)
        

async def updateProgressService(id: int , body: UpdateProgress , db: AsyncSession ):
    
    management = await db.execute(select(Management).where(Management.id == id))
    management = management.scalar_one_or_none()

    if not management:
        raise NotFoundException("Management")
    
    
    management.progress = body.progress
    await db.commit()
    return ManagementResponse.model_validate(management)


async def updateStatusService(id: int , body: UpdateStatus , db: AsyncSession , current_user: User ):

    management = await db.execute(select(Management).where(Management.id == id))
    management = management.scalar_one_or_none()

    
    #TODO: Test those condition using postman
    if current_user.role == UserRole.TEACHER:
        if body.progressStatus != ProgressStatus.IN_REVIEW:
            raise BadRequestException("invalid status for teacher")
        
        if management.managerId != current_user.id:
            raise UnauthorizedException("You are not the manager of this group")
        
        
    elif current_user.role == UserRole.ADMIN:
        if body.progressStatus != ProgressStatus.COMPLETED:
            raise BadRequestException("invalid status for admin")    

    
   

    sorted_status = []
    for item in ProgressStatus:
        sorted_status.append(item.value)

    old_status_index = sorted_status.index(management.progressStatus)
    new_status_index = sorted_status.index(body.progressStatus)

    if new_status_index < old_status_index:
        raise BadRequestException("You can not update the status to a previous status")
    
    if not management:
        raise NotFoundException("Management")

    management.progressStatus = body.progressStatus
    
    await db.commit()

    return ManagementResponse.model_validate(management)
    
    

async def getAllManagementsService(db: AsyncSession):
    managements = await db.execute(select(Management))
    managements = managements.scalars().all()
    return [ManagementResponse.model_validate(management) for management in managements]



async def deleteManagementService(id: int , db: AsyncSession ):
    management = await db.execute(select(Management).where(Management.id == id))
    management = management.scalar_one_or_none()
    if not management:
        raise NotFoundException("Management")
    await db.delete(management)

    notification = createNotificationService(
        db = db,
        notification=NotificationCreate(
            userId=management.managerId,
            title="Management Deleted",
            message=f"Management {management.id} has been deleted by admin",
            type=NotificationType.INFO,
            
        )
    )

        


    await db.commit()
    return 





async def getMyManagementsService(current_user: User , db: AsyncSession ):
    managements = await db.execute(select(Management).where((Management.managerId) == (current_user.id)))
    managements = managements.scalars().all()
    # print(managements[0].id)
    return [ManagementResponse.model_validate(management) for management in managements]
