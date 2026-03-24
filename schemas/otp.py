from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional


class ForgotPasswordRequest(BaseModel):
    email: EmailStr = Field(...)


class ForgotPasswordResponse(BaseModel):
    message: str


class VerifyOtpRequest(BaseModel):
    email: EmailStr = Field(...)
    otp: str = Field(..., min_length=4, max_length=4)


class VerifyOtpResponse(BaseModel):
    reset_token: str
    message: str


class ResetPasswordRequest(BaseModel):
    reset_token: str = Field(...)
    newPassword: str = Field(..., min_length=4)
    confirmPassword: str = Field(...)

    @validator("confirmPassword")
    def passwords_match(cls, v, values):
        if v != values.get("newPassword"):
            raise ValueError("Passwords do not match")
        return v


class ResetPasswordResponse(BaseModel):
    message: str
