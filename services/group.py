from fastapi import Depends 
from typing import Annotated

from error.exceptions import BadRequestException
from error.exceptions import UnauthorizedException , BadRequestException

from sqlalchemy import select 
from sqlalchemy.orm import selectinload
from db.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from models.Users import User , Student , UserRole
from models.Group import Group

from schemas.group import GroupCreate , GroupResponse

from auth.auth import CurrentUser

async def createGroupService(
    group:GroupCreate,
    current_user,
    db: AsyncSession ,
    ):


    result = await db.execute(
        select(Student).where(Student.id == current_user.id)
    )
    student = result.scalar_one_or_none()

    if not student or student.role != UserRole.STUDENT:
        raise UnauthorizedException("Leader must be a student")

    if student.groupId is not None:
        raise BadRequestException("You are already in a group")

    
    newGroup = Group(
        title=group.title,
        leaderId=current_user.id,
        students=[student]
    )
    db.add(newGroup)
    await db.commit()
    await db.refresh(newGroup)

    student.groupId = newGroup.id
    db.add(student)
    await db.commit()


    result = await db.execute(
        select(Group)
        .options(selectinload(Group.students))
        .where(Group.id == newGroup.id)
    )
    group_with_students = result.scalar_one()
    
    return GroupResponse.model_validate(group_with_students)





# async def updateGroupService(
#     group:GroupUpdate,
#     current_user,
#     db: AsyncSession,
#     ):
#     result = await db.execute(
#         select(Group).where(Group.id == current_user.groupId)
#     )
#     group = result.scalar_one_or_none()
#     if not group:
#         raise NotFoundException("Group")
#     group.title = group.title
#     db.add(group)
#     await db.commit()
#     await db.refresh(group)
#     return GroupResponse.model_validate(group)





async def getGroupService(current_user , db: AsyncSession):
    result = await db.execute(
        select(Group).where(Group.id == current_user.groupId)
    )
    group = result.scalar_one_or_none()
    if not group:
        raise NotFoundException("Group")
    return GroupResponse.model_validate(group)


async def getGroupMembersService(current_user , db: AsyncSession):
    result = await db.execute(
        select(Student).where(Student.groupId == current_user.groupId)
    )
    students = result.scalars().all()
    return [StudentResponse.model_validate(student) for student in students]


async def deleteGroupService(
    current_user , 
    groupId: int,
    db: AsyncSession
    ):
    result = await db.execute(
        select(Group).where(Group.id == current_user.groupId)
    )
    group = result.scalar_one_or_none()
    if not group:
        raise NotFoundException("Group")
    await db.delete(group)
    await db.commit()
    return {"message": "Group deleted successfully"}

async def getAllGroupService(
    db:AsyncSession
    ):
    groups = await db.execute(select(Group).options(selectinload(Group.students)))
    groups = groups.scalars().all()
    return [GroupResponse.model_validate(group) for group in groups]