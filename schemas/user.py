from pydantic import BaseModel , ConfigDict , EmailStr ,Field
from typing import Optional
from models.Users import UserRole
from datetime import datetime , date

class UserPublic(BaseModel):
    id: int
    fullName: str
    email: EmailStr
    role: UserRole
    birthDate: date
    isActive: bool
    createdBy: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)   


class StudentPublic(UserPublic):
    studentId: Optional[str] = None
    groupId: Optional[int] = None
    specialtyId: Optional[int] = None
    promo: int
    avgNote: float | None




class TeacherPublic(UserPublic):
    rate: float
    totalAssignedProjects: int




class AdminPublic(UserPublic):
    isSuperAdmin: bool

class CompanyPublic(UserPublic):
    companyName: str

class UserUpdate(BaseModel):
    fullName: str | None = None
    email: EmailStr | None = None
    role: UserRole | None = None
    birthDate: datetime | None = None
    password: str | None = None
    confirmPassword: str | None = None

class UserPrivate(UserPublic):
    password: str




    


class UserListItem(BaseModel):
    id: int
    fullName: str
    email: str
    role: UserRole
    isActive: bool

    studentId: str | None = None
    promo: int | None = None
    avgNote: float | None = None

    rate: float | None = None
    totalAssignedProjects: int | None = None

    isSuperAdmin: bool | None = None

    model_config = ConfigDict(from_attributes=True)


user_public_map = {
    UserRole.STUDENT: StudentPublic,
    UserRole.TEACHER: TeacherPublic,
    UserRole.ADMIN: AdminPublic,
    UserRole.SUPER_ADMIN: AdminPublic,
    UserRole.COMPANY: CompanyPublic,
}