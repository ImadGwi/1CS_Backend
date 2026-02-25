from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, Boolean, DateTime , Float , ForeignKey , CheckConstraint , Date 
from datetime import datetime , date
from typing import List
from enum import Enum

class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True , index=True , autoincrement=True)


    fullName: Mapped[str] = mapped_column(String(255))


    password: Mapped[str] = mapped_column(String(255))

    email: Mapped[str] = mapped_column(String(255), unique=False, index=True)

    birthDate: Mapped[date] = mapped_column(Date,  nullable=True)

    isActive: Mapped[bool] = mapped_column(Boolean, default=True)

    role: Mapped[UserRole] = mapped_column(String(50))

    # createdBy: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)



    
    lastSeen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
   
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


    
    



class Student(User):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(ForeignKey("users.id") , primary_key=True )

    # studentId: Mapped[str] = mapped_column(String(255), unique=True, index=True)


    promo : Mapped[int] = mapped_column(Integer ,  default=datetime.now().year)

    
    avgNote: Mapped[float | None] = mapped_column(Float, default=None)


    __mapper_args__ = {
        "polymorphic_identity": "student",
    }

    



    # groupId: Mapped[int] = mapped_column(Integer, ForeignKey("groups.id"), nullable=True)




    # group: Mapped["Group"] = relationship("Group", back_populates="students")


    
class Teacher(User):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)


    rate: Mapped[float] = mapped_column(Float, default=10)

    totalAssignedProjects: Mapped[int] = mapped_column(Integer, default=0)


    __mapper_args__ = {
        "polymorphic_identity": "teacher",
    }


    
   
    
    # projects: Mapped[List["Project"]] = relationship("Project", back_populates="teacher")

    



class Admin(User):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)


    isSuperAdmin: Mapped[bool] = mapped_column(Boolean, default=False)




    __mapper_args__ = {
        "polymorphic_identity": "admin",
    }


   