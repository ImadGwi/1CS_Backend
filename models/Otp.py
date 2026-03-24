from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from db.database import Base
from sqlalchemy.orm import relationship, mapped_column, Mapped
from datetime import datetime
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from models.Users import User


class Otp(Base):
    __tablename__ = "otps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    otp: Mapped[str] = mapped_column(String(10))           # plain-text (dev only)
    hashed_otp: Mapped[str] = mapped_column(String(255))  # bcrypt hash

    user: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    essays: Mapped[int] = mapped_column(Integer, default=0)

    purpose: Mapped[str] = mapped_column(String(50), default="forgot_password")
    isUsed: Mapped[bool] = mapped_column(Boolean, default=False)
    expiresAt: Mapped[datetime] = mapped_column(DateTime)

    # relationships
    owner: Mapped["User"] = relationship("User", foreign_keys=[user])

    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)