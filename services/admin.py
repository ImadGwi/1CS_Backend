from fastapi import UploadFile
from sqlalchemy import select , func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Type , List
from models.Users import User , Student , Teacher , Admin , UserRole ,SuperAdmin, Company
from models.Paginate import PaginationResult
from auth.auth import CurrentUser , generate_random_password , hash_password , CurrentUser2
from error.exceptions import NotFoundException , UnauthorizedException , BadRequestException , ConflictException
from utils.paginate import paginate
from schemas.user import StudentPublic , TeacherPublic , AdminPublic , UserPublic

from schemas.auth import RegisterCsvResponse , Register 
from schemas.admin import GetUserByAtt
from utils.password_email import send_password_email

def serialize_user(user: User):
    if isinstance(user, Student):
        return StudentPublic.model_validate(user)
    elif isinstance(user, Teacher):
        return TeacherPublic.model_validate(user)
    elif isinstance(user, Admin):
        return AdminPublic.model_validate(user)
  
    elif isinstance(user, Company):
        return CompanyPublic.model_validate(user)
    else:
        return UserPublic.model_validate(user)

        

ROLE_MODEL_MAP: dict[UserRole, Type[User]] = {
    UserRole.STUDENT: Student,
    UserRole.TEACHER: Teacher,
    UserRole.ADMIN: Admin,
    UserRole.SUPER_ADMIN: Admin,
    UserRole.COMPANY: Company,
}



async def createUserNoCommitService(current_user , register: Register , db: AsyncSession):
    query = select(User).where(func.lower(User.email) == register.email.lower())
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if user:
        raise ConflictException(resource="email")
        

    
    if register.role == UserRole.STUDENT:
        new_user = Student(
            fullName=register.fullName,
            password=hash_password(register.password),
            email=register.email,
            birthDate=register.birthDate,
            isActive=True,
            role=register.role,
            createdBy=current_user.id,
            studentId=register.studentId,
            promo=register.promo,
            avgNote=register.avgNote,
            specialtyId=register.specialtyId
        )
        
    elif register.role == UserRole.TEACHER:
        new_user = Teacher(
            fullName=register.fullName,
            email=register.email,
            password=hash_password(register.password),
            role=register.role,
            birthDate=register.birthDate,
            createdBy=current_user.id
        )
    elif register.role == UserRole.COMPANY:
        new_user = Company(
            fullName=register.fullName,
            email=register.email,
            password=hash_password(register.password),
            role=register.role,
            birthDate=register.birthDate,
            createdBy=current_user.id,
            # using fullName as fallback for companyName if no specific field is provided
            companyName=register.fullName 
        )
    else:
        raise BadRequestException("Invalid role")
    
    db.add(new_user)
    # await send_password_email(register.email, register.password, register.fullName)



    return new_user



async def registerService(current_user: CurrentUser , register: Register , db: AsyncSession):
    query = select(User).where(User.email == register.email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if user:
        raise ConflictException(resource="email")
        
    #TODO: ask malek when register one need i make random password?
        # answer : random 
    # register.password = generate_random_password()
    
    new_user = await createUserNoCommitService(
        current_user=current_user,
        register=register,
        db=db
    )
    db.add(new_user)
    await send_password_email(register.email, register.password, register.fullName)
    await db.commit()
    await db.refresh(new_user)

    return new_user

async def registerCsvService(
    current_user,
    register: UploadFile,
    db: AsyncSession
):

    

    import csv
    import io
    from pydantic import ValidationError

    content = await register.read()
    decoded = content.decode("utf-8-sig")

    reader = csv.DictReader(io.StringIO(decoded))

    registered = []
    skipped = []
    invalid_rows = []

    for row in reader:
        row["password"] = generate_random_password()

        try:
            # print(row)
            register_data = Register(**row)
        except ValidationError as e:
            invalid_rows.append({
                "fullName": row["fullName"],
                "email": row["email"],
                "role": row["role"],
                "errors": e.errors()
            })
            continue

        try:
            user = await createUserNoCommitService(
                current_user=current_user,
                register=register_data,
                db=db
            )

            registered.append({
                "fullName": user.fullName,
                "email": user.email,
                "role":user.role,
                "password": row["password"]
            })

            await db.commit()
            await db.refresh(user)

        except ConflictException:
            skipped.append(register_data.email)


    return RegisterCsvResponse.model_validate({
        "registered": registered,
        "skipped": skipped,
        "invalid_rows": invalid_rows
    })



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


async def getAllUsersByAnyAttributeService(
    body: GetUserByAtt,
    db: AsyncSession,
):
    query = select(User).where(getattr(User, body.attribute) == body.value)
    result = await db.execute(query)
    user = result.scalars().all()
    if not user:
        raise NotFoundException(resource="User")

    users = []


    for u in user:
        users.append({
            "id": u.id,
            "fullName": u.fullName,
            "email": u.email,
            "role": u.role,
            "isActive": u.isActive,
            "studentId": getattr(u, "studentId", None),
            "promo": getattr(u, "promo", None),
            "avgNote": getattr(u, "avgNote", None),
            "rate": getattr(u, "rate", None),
            "totalAssignedProjects": getattr(u, "totalAssignedProjects", None),
            "isSuperAdmin": getattr(u, "isSuperAdmin", None),   
            "groupId": getattr(u, "groupId", None),
            
            })
    return users
    # return 0

async def searchTeachersByEmailService(
    db: AsyncSession,
    email: str,
    page: int = 1,
    page_size: int = 10,
    isActive: bool | None = None,
) -> PaginationResult:
    
    query = select(Teacher).where(Teacher.role == UserRole.TEACHER)
    
    if email and email.strip():
        search_pattern = f"%{email.strip().lower()}%"
        query = query.where(Teacher.email.ilike(search_pattern))
    
    if isActive is not None:
        query = query.where(Teacher.isActive == isActive)
    
    query = query.order_by(Teacher.email)
    
    items, total = await paginate(db, query, page, page_size)
    
    serialized_items = [TeacherPublic.model_validate(teacher) for teacher in items]
    
    return PaginationResult(
        page=page,
        page_size=page_size,
        total=total,
        total_pages=(total + page_size - 1) // page_size if total > 0 else 0,
        items=serialized_items
    )


async def searchTeachersByEmailExactService(
    db: AsyncSession,
    email: str,
) -> Teacher | None:
    
    query = select(Teacher).where(
        Teacher.role == UserRole.TEACHER,
        Teacher.email == email
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()