from db.database import Base
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import List , Optional , TYPE_CHECKING



if TYPE_CHECKING:
    from models.Topic import Topic
    from models.Group import Group

class Hope(Base):
    __tablename__ = "hopes"
    id: Mapped[int] = mapped_column(Integer, primary_key=True , index=True)
    topicId: Mapped[int] = mapped_column(Integer, ForeignKey("topics.id") , index=True)
    groupId: Mapped[int] = mapped_column(Integer, ForeignKey("groups.id") , index=True)
    order: Mapped[int] = mapped_column(Integer , nullable=False , min=1)

    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now )

    topic: Mapped["Topic"] = relationship("Topic", foreign_keys=[topicId])
    group: Mapped["Group"] = relationship("Group", foreign_keys=[groupId])