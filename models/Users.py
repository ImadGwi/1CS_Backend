from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, Boolean, DateTime , Float , ForeignKey , CheckConstraint , Date 
from datetime import datetime , date
from typing import List, TYPE_CHECKING
from enum import Enum

if TYPE_CHECKING:
    from models.Group import Group
    from models.Topic import Topic
    from models.Annonce import Annonce

class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"
    COMPANY = "company"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True , index=True , autoincrement=True)


    fullName: Mapped[str] = mapped_column(String(255))


    password: Mapped[str] = mapped_column(String(255))

    email: Mapped[str] = mapped_column(String(255), unique=False, index=True)

    birthDate: Mapped[date] = mapped_column(Date,  nullable=True)

    isActive: Mapped[bool] = mapped_column(Boolean, default=True)

    role: Mapped[UserRole] = mapped_column(String(50))

    createdBy: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)



    
    lastSeen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
   
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    topics: Mapped[List["Topic"]] = relationship("Topic", back_populates="owner", foreign_keys="Topic.createdBy")

    __mapper_args__ = {
        "polymorphic_on": role,
        "polymorphic_identity": "user",
        "with_polymorphic": "*",
    }

class SuperAdmin(User):
    __tablename__ = "super_admins"

    id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True, use_existing_column=True)

    __mapper_args__ = {
        "polymorphic_identity": "super_admin",
    }   
    




class Student(User):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True, use_existing_column=True)

    studentId: Mapped[str] = mapped_column(String(30), unique=True, index=True)


    promo : Mapped[int] = mapped_column(Integer ,  default=datetime.now().year)

    
    avgNote: Mapped[float | None] = mapped_column(Float, default=None)

    groupId: Mapped[int] = mapped_column(Integer, ForeignKey("groups.id" , ondelete="SET NULL"), nullable=True)
    specialtyId: Mapped[int] = mapped_column(Integer, ForeignKey("specialties.id" , ondelete="SET NULL"), nullable=True)


    group: Mapped["Group"] = relationship("Group", back_populates="students" , foreign_keys="Student.groupId")
    join_reqs: Mapped[List["JoinReq"]] = relationship("JoinReq", back_populates="student")

    __mapper_args__ = {
        "polymorphic_identity": "student",
    }

    

    
class Teacher(User):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True, use_existing_column=True)


    rate: Mapped[float] = mapped_column(Float, default=10)

    totalAssignedProjects: Mapped[int] = mapped_column(Integer, default=0)


    __mapper_args__ = {
        "polymorphic_identity": "teacher",
    }


    # projects: Mapped[List["Project"]] = relationship("Project", back_populates="teacher")
    # annonces: Mapped[List["Annonce"]] = relationship("Annonce", back_populates="sender")

    




class Admin(User):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True, use_existing_column=True)


    isSuperAdmin: Mapped[bool] = mapped_column(Boolean, default=False)




    __mapper_args__ = {
        "polymorphic_identity": "admin",
    }


class Company(User):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True, use_existing_column=True)

    companyName: Mapped[str] = mapped_column(String(255), unique=True, index=True)

    __mapper_args__ = {
        "polymorphic_identity": "company",
    }