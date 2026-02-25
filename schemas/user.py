from pydantic import BaseModel , ConfigDict , EmailStr ,Field
from typing import Optional
from models.Users import UserRole
from datetime import datetime

class UserPublic(BaseModel):
    id: int
    fullName: str
    email: EmailStr
    role: UserRole
    birthDate: datetime

    model_config = ConfigDict(from_attributes=True)   


class StudentPublic(UserPublic):
    promo: int
    avgNote: float | None




class TeacherPublic(UserPublic):
    rate: float
    totalAssignedProjects: int




class AdminPublic(UserPublic):
    isSuperAdmin: bool

class UserUpdate(BaseModel):
    fullName: str | None = None
    email: EmailStr | None = None
    role: UserRole | None = None
    birthDate: datetime | None = None
    password: str | None = None
    confirmPassword: str | None = None

class UserPrivate(UserPublic):
    password: str
    




user_public_map = {
    UserRole.STUDENT: StudentPublic,
    UserRole.TEACHER: TeacherPublic,
    UserRole.ADMIN: AdminPublic,
    UserRole.SUPER_ADMIN: AdminPublic,
}