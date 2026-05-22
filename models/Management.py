from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey , Boolean , Text , JSON , CheckConstraint
from sqlalchemy.ext.mutable import MutableList
from datetime import datetime , date
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.Group import Group
    from models.Topic import Topic
    from models.Users import Teacher

class ProgressStatus(str , Enum):
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    COMPLETED = "completed"
    

class Management(Base):
    __tablename__ = "managements"

    id : Mapped[int] = mapped_column(Integer , primary_key=True , index=True)

    groupId: Mapped[int] = mapped_column(Integer ,  ForeignKey("groups.id") ,nullable=False )
    topicId : Mapped[int] = mapped_column(Integer , ForeignKey("topics.id") , nullable=False)
    managerId : Mapped[int] = mapped_column(Integer , ForeignKey("teachers.id") , nullable=True)
    otherManagers : Mapped[list[int]] = mapped_column(MutableList.as_mutable(JSON) , nullable=True)
    progress: Mapped[float] = mapped_column(Float , default=0.0 )
    progressStatus: Mapped[ProgressStatus] = mapped_column(String(30) , default=ProgressStatus.IN_PROGRESS)
    #max = 100.0
    __table_args__ = (
        CheckConstraint('progress >= 0 AND progress <= 100.0', name='check_progress_range'),
    )
    
    #relationships
    group: Mapped["Group"] = relationship("Group")
    topic: Mapped["Topic"] = relationship("Topic")
    teacher: Mapped["Teacher"] = relationship("Teacher")

    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now )

    
