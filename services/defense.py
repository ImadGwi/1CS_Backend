from models import Student
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional

from schemas.defense import DefenseCreate, DefenseUpdate, DefenseResponse, DefenseFullJoin , DefenseDecision
from models.Defense import Defense , DefenseStatus
from models.Users import Teacher
from error.exceptions import NotFoundException, BadRequestException
from utils.paginate import paginate
from utils.session import has_datetime_conflict
from models.Paginate import PaginationResult
from services.management import getManagementService
from models.Group import Group
from models.Users import UserRole , Student , Teacher
from  models.Management import Management
from services.management import getMyManagementsService
async def createDefenseService(defense: DefenseCreate, db: AsyncSession) -> DefenseResponse:
    # Ensure management exists
    management = await getManagementService(defense.managementId, db)

    # Validate defenseHead
   
    
    
    new_defense = Defense(
        managementId=defense.managementId,
        resume=defense.resume,
        justification=defense.justification,
        challenges=defense.challenges
    )
    db.add(new_defense)
    await db.commit()
    await db.refresh(new_defense)
    return DefenseResponse.model_validate(new_defense)

async def getDefenseService(db: AsyncSession, id: int, fullJoin: bool = False) -> DefenseResponse | DefenseFullJoin:
    query = select(Defense).where(Defense.id == id)
    if fullJoin:
        query = query.options(selectinload(Defense.management))
        
    result = await db.execute(query)
    defense = result.scalar_one_or_none()
    if not defense:
        raise NotFoundException("Defense")
        
    if fullJoin:
        return DefenseFullJoin.model_validate(defense)
    return DefenseResponse.model_validate(defense)

async def updateDefenseService(db: AsyncSession, id: int, defense: DefenseUpdate) -> DefenseResponse:
    result = await db.execute(select(Defense).where(Defense.id == id))
    result = result.scalar_one_or_none()
    if not result:
        raise NotFoundException("Defense")



    if defense.defeanseHead:
        head_result = await db.execute(select(Teacher).where(Teacher.id == defense.defeanseHead))
        if not head_result.scalar_one_or_none():
            raise NotFoundException("Defense head")

    # Validate defenseJury (integrity)
    if defense.defeanseJury:
        jury_ids = [jury.ID for jury in defense.defeanseJury]
        if jury_ids:
            jury_result = await db.execute(select(Teacher).where(Teacher.id.in_(jury_ids)))
            found_teachers = jury_result.scalars().all()
            found_ids = {t.id for t in found_teachers}
            missing = set(jury_ids) - found_ids
            if missing:
                raise BadRequestException(detail=f"Jury member(s) not found as Teachers: {missing}")

    if defense.defenseLocation and defense.startDefenseDate and defense.endDefenseDate:
        result_defenses = await db.execute(select(Defense).where(Defense.defenseLocation == defense.defenseLocation))
        existing_defenses = result_defenses.scalars().all()
        for existing in existing_defenses:
            if existing.startDefenseDate and existing.endDefenseDate:
                if has_datetime_conflict(
                    defense.startDefenseDate,
                    defense.endDefenseDate,
                    existing.startDefenseDate,
                    existing.endDefenseDate
                ):
                    raise BadRequestException(detail="Room conflict detected for the given datetime.")

    




        
    for key, value in defense.model_dump(exclude_unset=True).items():
        setattr(result, key, value)

    await db.commit()
    await db.refresh(result)
    
    return DefenseResponse.model_validate(result)

async def demandDefenseService(db: AsyncSession, id: int, teacherId: int) -> DefenseResponse:
    result = await db.execute(select(Defense).where(Defense.id == id))
    defense = result.scalar_one_or_none()
    if not defense:
        raise NotFoundException("Defense")

    result = await db.execute(select(Teacher).where(Teacher.id == teacherId))
    teacher = result.scalar_one_or_none()
    if not teacher:
        raise NotFoundException("Teacher")


    management = await getManagementService(defense.managementId, db)

    if teacher.id != management.managerId:
        raise BadRequestException("Teacher is not the defense head")
    if defense.defenseLocation or defense.startDefenseDate or defense.endDefenseDate or defense.masterGrade  or defense.engineerGrade:
        raise BadRequestException("Defense is already set")
    defense.status = DefenseStatus.PENDING
    await db.commit()
    await db.refresh(defense)
    return DefenseResponse.model_validate(defense)

async def decisionDefenseService(db: AsyncSession, id: int, teacherId: int , body: DefenseDecision) -> DefenseResponse:
    result = await db.execute(select(Defense).where(Defense.id == id))
    defense = result.scalar_one_or_none()
    if not defense:
        raise NotFoundException("Defense")

    result = await db.execute(select(Teacher).where(Teacher.id == teacherId))
    teacher = result.scalar_one_or_none()
    if not teacher:
        raise NotFoundException("Teacher")

    if  defense.status != DefenseStatus.PENDING:
        raise BadRequestException("Defense status is not pending")
    
    defense.status = body.status
    defense.reason = body.reason

    await db.commit()
    await db.refresh(defense)
    return DefenseResponse.model_validate(defense)


async def deleteDefenseService(db: AsyncSession, id: int):
    result = await db.execute(select(Defense).where(Defense.id == id))
    defense = result.scalar_one_or_none()
    if not defense:
        raise NotFoundException("Defense")
    await db.delete(defense)
    await db.commit()

async def getAllDefensesService(
    db: AsyncSession, 
    fullJoin: bool = False,
    page: int = 1, 
    limit: int = 10
) -> PaginationResult[DefenseResponse | DefenseFullJoin]:
    query = select(Defense)
    if fullJoin:
        query = query.options(selectinload(Defense.management))
        
    items, total = await paginate(db, query, page, limit)

    return PaginationResult(
        page=page,
        page_size=limit,
        total=total,
        total_pages=total // limit + (1 if total % limit > 0 else 0),
        items=items
    )




async def getMyDefensesService(
    current_user,
    db: AsyncSession, 
    fullJoin: bool = False,
) -> list[DefenseResponse | DefenseFullJoin]:

    if current_user.role == UserRole.TEACHER:

        mngs= await getMyManagementsService(current_user, db)
        mng_ids = []
        for item in mngs:
            mng_ids.append(item.id)
    elif current_user.role == UserRole.STUDENT:
        groupId = await db.execute(select(Student.groupId).where(Student.id == current_user.id))
        groupId = groupId.scalar_one_or_none()
        print(groupId)
        if not groupId:
            raise NotFoundException("Group")
        mng_ids = await db.execute(select(Management.id).where(Management.groupId == groupId))
        mng_ids = mng_ids.scalars().all()
        print(mng_ids)
        

    query = select(Defense).where(Defense.managementId.in_(mng_ids))
   
    if fullJoin:
        query = query.options(selectinload(Defense.management) , selectinload(Defense.room))
        
    result = await db.execute(query)
    defenses = result.scalars().all()
    if fullJoin:
        return [DefenseFullJoin.model_validate(defense) for defense in defenses]
    return [DefenseResponse.model_validate(defense) for defense in defenses]

    