from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Type , List
from models.Users import User , Student , Teacher , Admin , UserRole ,SuperAdmin
from models.Paginate import PaginationResult
from auth.auth import CurrentUser
from error.exceptions import NotFoundException , UnauthorizedException , BadRequestException
from utils.paginate import paginate
from schemas.user import StudentPublic , TeacherPublic , AdminPublic , UserPublic

def serialize_user(user: User):
    if isinstance(user, Student):
        return StudentPublic.model_validate(user)
    elif isinstance(user, Teacher):
        return TeacherPublic.model_validate(user)
    elif isinstance(user, Admin):
        return AdminPublic.model_validate(user)
    elif isinstance(user, SuperAdmin):
        return AdminPublic.model_validate(user)
    else:
        return UserPublic.model_validate(user)

        

ROLE_MODEL_MAP: dict[UserRole, Type[User]] = {
    UserRole.STUDENT: Student,
    UserRole.TEACHER: Teacher,
    UserRole.ADMIN: Admin,
    UserRole.SUPER_ADMIN: Admin,
}


async def getAllUsersByRoleService(
    db: AsyncSession,
    role: UserRole | None,
    page: int = 1,
    page_size: int = 10,
    isActive: bool | None = None,
    ):
    """
    Retrieve all users matching the specified role with pagination.
    Falls back to base User model if role is not mapped.
    """

    if role is None:
        model = User
        query = select(User)
    else:
        model = ROLE_MODEL_MAP.get(role, User)
        query = select(model)
        if hasattr(model, "role"):
            query = query.where(model.role == role)

    if isActive is not None:
        query = query.where(model.isActive == isActive)

    items, total = await paginate(db, query, page, page_size)

    from schemas.user import UserListItem
    from sqlalchemy import inspect as sa_inspect

    def to_user_list_item(user: User) -> UserListItem:
        """
        With joined-table inheritance + with_polymorphic='*', child class .id
        maps to the child FK column which can be NULL when the ORM loads via
        the base query. We fall back to the ORM identity_key which always holds
        the real users.id primary key value.
        """
        state = sa_inspect(user)
        real_id = user.id
        if real_id is None and state.identity_key:
            real_id = state.identity_key[1][0]

        return UserListItem(
            id=real_id,
            fullName=user.fullName,
            email=user.email,
            role=user.role,
            isActive=user.isActive,
            studentId=getattr(user, "studentId", None),
            promo=getattr(user, "promo", None),
            avgNote=getattr(user, "avgNote", None),
            rate=getattr(user, "rate", None),
            totalAssignedProjects=getattr(user, "totalAssignedProjects", None),
            isSuperAdmin=getattr(user, "isSuperAdmin", None),
        )

    serialized_items = [to_user_list_item(user) for user in items]

    return PaginationResult(
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total // page_size + (1 if total % page_size else 0),
        items=serialized_items
        )
    


async def changeStateUserService(
    db: AsyncSession , 
    current_user: CurrentUser,
    id: int , 
    newState: bool,
    ):
    query = select(User).where(User.id == id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if not user:
        raise NotFoundException(resource="User")

    if current_user.role == UserRole.ADMIN and user.role in [UserRole.SUPER_ADMIN , UserRole.ADMIN] : 
        raise UnauthorizedException("You are not authorized to disable this user")
    
    if user.isActive == newState:
        raise BadRequestException("User is already in this state")

    if user.role == UserRole.SUPER_ADMIN:
        raise UnauthorizedException("Super admin cannot be disabled")

    user.isActive = newState
    await db.commit()
    await db.refresh(user)  
    return user
