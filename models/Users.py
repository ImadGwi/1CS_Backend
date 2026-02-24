from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, DateTime
from datetime import datetime
from typing import List
from enum import Enum

class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"


class User(Base):
    """
    Represents a registered user of the application.
    """
    __tablename__ = "users"     # database table name

    # ── Columns ──────────────────────────────

    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    
    username: Mapped[str] = mapped_column(String(255), unique=True, index=True)

    email: Mapped[str] = mapped_column(String(255), unique=False, index=True)

    password: Mapped[str] = mapped_column(String(255))

    isActive: Mapped[bool] = mapped_column(Boolean, default=True)

    role: Mapped[UserRole] = mapped_column(String(50), default=UserRole.STUDENT)

    isOnline: Mapped[bool] = mapped_column(Boolean, default=False)

    
    lastSeen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    
