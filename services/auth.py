from fastapi import Response , HTTPException , status , UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta
from auth.auth import create_access_token , verify_password , verify_access_token , CurrentUser , hash_password
from core.config import settings
from models.Users import User , Student , Teacher , Admin , Company , UserRole , SuperAdmin
from schemas.auth import Login , AuthResponse , Token , UserPublic , Register , RegisterSuperAdmin , UpdatePassword
from error.exceptions import InvalidCredentialsException , NotFoundException ,  ConflictException , UnauthorizedException


async def createUserNoCommitService(current_user: CurrentUser , register: Register , db: AsyncSession):
    query = select(User).where(User.email == register.email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if user:
        raise ConflictException(resource="email")
        

    
    if register.role == UserRole.STUDENT:
        new_user = Student(
            fullName=register.fullName,
            email=register.email,
            password=hash_password(register.password),
            role=register.role,
            birthDate=register.birthDate,
            createdBy=current_user.id,
            avgNote=register.avgNote,
            studentId=register.studentId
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
    elif register.role == UserRole.ADMIN:
        new_user = Admin(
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
        new_user = User(
            fullName=register.fullName,
            email=register.email,
            password=hash_password(register.password),
            role=register.role,
            birthDate=register.birthDate,
            createdBy=current_user.id
        )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user


async def loginService(login: Login , response: Response , db: AsyncSession):

    query = select(User).where(User.email == login.email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise InvalidCredentialsException()

    
    
    if not verify_password(login.password, user.password):
        raise InvalidCredentialsException()
    
    if not user.isActive:
        raise UnauthorizedException("Your account is not activated")
    
    access_token_expires = timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    access_token = create_access_token(data = 
    {
        "sub": str(user.id),
        "role": user.role
    }, 
    expires_delta=access_token_expires)

    refresh_token_expires = timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    refresh_token = create_access_token(data = 
    {
        "sub": str(user.id),
        "role": user.role
    }, 
    expires_delta=refresh_token_expires)

    response.set_cookie(
    key="refresh",  
    value=refresh_token,
    httponly=True,
    secure=False,  # True in production (HTTPS)
    samesite="strict",
    max_age=60 * 60 * 24 * settings.REFRESH_TOKEN_EXPIRE_DAYS,
    path="/"
    )
    return AuthResponse(
       token=Token(
        access_token=access_token,
        token_type="bearer"
       ),
        user=UserPublic(
            fullName=user.fullName,
            id=user.id,
            email=user.email,
            role=user.role,
            birthDate=user.birthDate,
            isActive=user.isActive,
            createdBy=user.createdBy
            
        )
            
    )




async def refreshTokenService(response: Response , db: AsyncSession , refresh: str):
    if not refresh:
        raise InvalidCredentialsException()
    user_id = verify_access_token(refresh)


    query = select(User).where(User.id == int(user_id))
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        raise NotFoundException(resource="User")
    
    access_token_expires = timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    access_token = create_access_token(data = 
    {
        "sub": str(user.id),
        "role": user.role
    }, 
    expires_delta=access_token_expires)

    return RefreshResponse(
        token=Token(
            access_token=access_token, 
            token_type="bearer"
            )
    )



async def registerService(current_user: CurrentUser , register: Register , db: AsyncSession):
    query = select(User).where(User.email == register.email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if user:
        raise ConflictException(resource="email")
        

    
    if register.role == UserRole.STUDENT:
        new_user = Student(
            fullName=register.fullName,
            email=register.email,
            password=hash_password(register.password),
            role=register.role,
            birthDate=register.birthDate,
            createdBy=current_user.id,
            avgNote=register.avgNote,
            studentId=register.studentId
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
    elif register.role == UserRole.ADMIN:
        new_user = Admin(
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
            companyName=register.fullName
        )
    else:
        new_user = User(
            fullName=register.fullName,
            email=register.email,
            password=hash_password(register.password),
            role=register.role,
            birthDate=register.birthDate,
            createdBy=current_user.id
        )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user
    


async def registerSuperAdminService(register: RegisterSuperAdmin , db: AsyncSession):
    query = select(User).where(User.email == register.email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if user:
        raise ConflictException(resource="email")

    new_user = SuperAdmin(
        fullName=register.fullName,
        email=register.email,
        password=hash_password(register.password),
        role=register.role,
        birthDate=register.birthDate,
        createdBy=None
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user



async def registerCsvService(current_user: CurrentUser , register: UploadFile , db: AsyncSession):
    import csv
    import io
    from pydantic import ValidationError

    content = await register.read()
    decoded = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(decoded))

    results = []
    skipped = []

    for row in reader:
        # Validate row against Register schema
        try:
            register_data = Register(**row)
        except ValidationError as e:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid row data: {row} — {e.errors()}"
            )

        plain_password = register_data.password

        try:
            # Delegate to registerService for creation + duplicate check
            new_user = await registerService(current_user=current_user, register=register_data, db=db)
            results.append({
                "fullName": new_user.fullName,
                "email": new_user.email,
                "role": new_user.role,
                "password": plain_password,
            })
        except ConflictException:
            # Email already exists — skip silently
            skipped.append(register_data.email)

    return {"registered": results, "skipped": skipped}


async def updatePasswordService2(current_user :CurrentUser , update_password : UpdatePassword , db: AsyncSession):

    query = select(User).where(User.id == current_user.id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise NotFoundException(resource="User")

    if not verify_password(update_password.oldPassword, user.password):
        raise InvalidCredentialsException()

    user.password = hash_password(update_password.newPassword)
    await db.commit()
    await db.refresh(user)

    return user   


async def registerCsvService2(
    current_user: CurrentUser,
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

        try:
            register_data = Register(**row)
        except ValidationError as e:
            invalid_rows.append(row)
            continue

        try:
            user = await createUserNoCommitService(
                current_user=current_user,
                register=register_data,
                db=db
            )

            registered.append({
                "fullName": user.fullName,
                "email": user.email
            })

        except ConflictException:
            skipped.append(register_data.email)

    return {
        "registered": registered,
        "skipped": skipped,
        "invalid_rows": invalid_rows
    }