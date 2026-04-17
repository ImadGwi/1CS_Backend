from pydantic import BaseModel , ConfigDict , EmailStr ,Field , validator
from typing import Optional , List
from models.Users import UserRole
from datetime import datetime
from schemas.user import UserPublic
class AuthBase(BaseModel):
    email: EmailStr = Field(...)
    password: str = Field(... , min_length=4)
    
    model_config = ConfigDict(from_attributes=True)   


class Login(AuthBase):
    pass


class RegisterSuperAdmin(AuthBase):
    confirmPassword: str = Field(...)
    fullName: str = Field(...)
    role: UserRole = Field(default=UserRole.SUPER_ADMIN)
    birthDate: datetime


    @validator("confirmPassword")
    def confirm_password(cls, v, values):
        if v != values["password"]:
            raise ValueError("Passwords do not match")
        return v


    
class Register(AuthBase):
    fullName: str = Field(...)
    role: UserRole = Field(default=UserRole.STUDENT)
    birthDate: datetime
    studentId: Optional[str] = Field(default=None)
    specialtyId: Optional[int] = Field(default=None)
    
    avgNote: Optional[float] = Field(default=None)
    promo: Optional[int] = Field(default=None)
    rate: Optional[float] = Field(default=None)
    totalAssignedProjects: Optional[int] = Field(default=None)

    @validator("studentId", "avgNote", "promo", "rate", "totalAssignedProjects","specialtyId", pre=True)
    def empty_str_to_none(cls, v):
        if v == "" or v is None:
            return None
        return v


class Token(BaseModel):
    access_token: str
    token_type: str

class AuthResponse(BaseModel):
    token: Token
    user: UserPublic

class RefreshResponse(BaseModel):
    token: Token


class UpdatePassword(BaseModel):
    oldPassword: str = Field(...)
    newPassword: str = Field(...)
    confirmPassword: str = Field(...)

    @validator("confirmPassword")
    def confirm_password(cls, v, values):
        if v != values["newPassword"]:
            raise ValueError("Passwords do not match")
        return v


class RegisteredUser(BaseModel):
    fullName: str
    email: str
    role:str
    password: str

class InvalidRow(BaseModel):
    fullName: str
    email: str
    role: str
    errors: List[dict]

class RegisterCsvResponse(BaseModel):
    registered: List[RegisteredUser]
    skipped: List[str]
    invalid_rows: List[InvalidRow]


