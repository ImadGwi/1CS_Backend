from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey , Boolean , Text , JSON
from sqlalchemy.ext.mutable import MutableList
from datetime import datetime , date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.Group import Group
    from models.Topic import Topic
    from models.Users import Teacher

class Management(Base):
    __tablename__ = "managements"

    id : Mapped[int] = mapped_column(Integer , primary_key=True , index=True)

    groupId: Mapped[int] = mapped_column(Integer ,  ForeignKey("groups.id") ,nullable=False )
    topicId : Mapped[int] = mapped_column(Integer , ForeignKey("topics.id") , nullable=False)
    managerId : Mapped[int] = mapped_column(Integer , ForeignKey("teachers.id") , nullable=True)
    otherManagers : Mapped[list[int]] = mapped_column(MutableList.as_mutable(JSON) , nullable=True)
    
    #relationships
    group: Mapped["Group"] = relationship("Group")
    topic: Mapped["Topic"] = relationship("Topic")
    teacher: Mapped["Teacher"] = relationship("Teacher")

    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    
