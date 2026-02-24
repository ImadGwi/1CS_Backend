from pydantic import BaseModel , ConfigDict , EmailStr ,Field
from typing import Optional
from models.Users import UserRole

class AuthBase(BaseModel):
    username: str = Field(... , min_length=3 , max_length=50)
    password: str = Field(... , min_length=4)
    model_config = ConfigDict(from_attributes=True)   


class Login(AuthBase):
    pass

class Register(AuthBase):
    email: EmailStr
    role: UserRole = Field(default=UserRole.STUDENT)


class Token(BaseModel):
    access_token: str
    token_type: str

class AuthResponse(BaseModel):
    token: Token
    # user: UserPublic

class RefreshResponse(BaseModel):
    token: Token
    