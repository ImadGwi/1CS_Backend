from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta

import jwt

from auth.auth import hash_password, verify_password, create_access_token
from core.config import settings
from models.Users import User
from models.Otp import Otp
from schemas.otp import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    VerifyOtpRequest,
    VerifyOtpResponse,
    ResetPasswordRequest,
    ResetPasswordResponse,
)
from utils.otp import generate_otp
from utils.email import send_otp_email
from error.exceptions import (
    NotFoundException,
    BadRequestException,
    InvalidCredentialsException,
)


# ---------------------------------------------------------------------------
# Forgot Password — Step 1: send OTP
# ---------------------------------------------------------------------------

async def forgotPasswordService(
    body: ForgotPasswordRequest,
    db: AsyncSession,
    ) -> ForgotPasswordResponse:

    # 1. Fetch user
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()
    if not user:
        # Return a generic message to avoid email enumeration
        print(f"SERVICE: No user found for email '{body.email}' — returning generic response (no email sent)")
        return ForgotPasswordResponse(
            message="If an account with that email exists, an OTP has been sent."
        )


    # 2. Invalidate previous unused OTPs for this user + purpose
    await db.execute(
        update(Otp)
        .where(
            Otp.user == user.id,
            Otp.purpose == "forgot_password",
            Otp.isUsed == False,
        )
        .values(isUsed=True)
    )
    await db.flush()

    # 3. Generate OTP
    plain_otp = generate_otp()
    hashed_otp = hash_password(plain_otp)
    expires_at = datetime.now() + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)

    # 4. Persist OTP row
    otp_row = Otp(
        otp=plain_otp,          # stored plain-text (dev only — remove column later)
        hashed_otp=hashed_otp,
        user=user.id,
        purpose="forgot_password",
        isUsed=False,
        expiresAt=expires_at,
    )
    db.add(otp_row)
    await db.commit()

    # 5. Send email (fire-and-forget style; any SMTP error bubbles up as 500)
    print(f"SERVICE: Preparing to send OTP to user '{user.fullName}' at '{user.email}'")
    await send_otp_email(to=user.email, otp=plain_otp, full_name=user.fullName)


    return ForgotPasswordResponse(
        message="If an account with that email exists, an OTP has been sent."
    )


# ---------------------------------------------------------------------------
# Verify OTP — Step 2: validate OTP, return reset_token
# ---------------------------------------------------------------------------

async def verifyOtpService(
    body: VerifyOtpRequest,
    db: AsyncSession,
) -> VerifyOtpResponse:

    # 1. Fetch user
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()
    if not user:
        raise BadRequestException("Invalid email or OTP")

    # 2. Fetch latest unused forgot_password OTP for this user
    result = await db.execute(
        select(Otp)
        .where(
            Otp.user == user.id,
            Otp.purpose == "forgot_password",
            Otp.isUsed == False,
        )
        .order_by(Otp.createdAt.desc())
        .limit(1)
    )
    otp_row = result.scalar_one_or_none()

    if not otp_row:
        raise BadRequestException("No active OTP found. Please request a new one.")

    # 3. Check if OTP is used
    if otp_row.isUsed:
        raise BadRequestException("OTP is no longer valid.")

    # 4. Check expiry
    if datetime.now() > otp_row.expiresAt:
        otp_row.isUsed = True
        await db.commit()
        raise BadRequestException("OTP has expired. Please request a new one.")

    # 5. Check attemps
    if otp_row.essays >= 3:
        otp_row.isUsed = True
        await db.commit()
        raise BadRequestException("OTP has been used too many times. Please request a new one.")

    # 6. Verify OTP
    if not verify_password(body.otp, otp_row.hashed_otp):
        otp_row.essays += 1
        await db.commit()
        raise BadRequestException("Invalid OTP.")
    
    

    # 7. Mark OTP as used
    otp_row.isUsed = True
    await db.commit()

    # 8. Issue short-lived reset token
    reset_token = create_access_token(
        data={"sub": str(user.id), "purpose": "reset"},
        expires_delta=timedelta(minutes=settings.RESET_TOKEN_EXPIRE_MINUTES),
    )

    return VerifyOtpResponse(
        reset_token=reset_token,
        message="OTP verified. Use the reset_token to set your new password.",
    )


# ---------------------------------------------------------------------------
# Reset Password — Step 3: set new password using reset_token
# ---------------------------------------------------------------------------

async def resetPasswordService(
    body: ResetPasswordRequest,
    db: AsyncSession,
) -> ResetPasswordResponse:

    # 1. Decode reset token
    try:
        payload = jwt.decode(
            body.reset_token,
            settings.SECRET_KEY.get_secret_value(),
            algorithms=[settings.ALGORITHM],
        )
    except jwt.ExpiredSignatureError:
        raise BadRequestException("Reset token has expired. Please start over.")
    except jwt.PyJWTError:
        raise InvalidCredentialsException("Invalid reset token.")

    # 2. Validate purpose claim
    if payload.get("purpose") != "reset":
        raise InvalidCredentialsException("Invalid reset token.")

    user_id = payload.get("sub")
    if not user_id:
        raise InvalidCredentialsException("Invalid reset token.")

    # 3. Fetch user
    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()
    if not user:
        raise NotFoundException(resource="User")

    # 4. Hash and save new password
    user.password = hash_password(body.newPassword)
    await db.commit()

    return ResetPasswordResponse(message="Password has been reset successfully.")
