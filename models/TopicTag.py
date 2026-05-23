from typing import TYPE_CHECKING
from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey, Enum as SAEnum
from enum import Enum

if TYPE_CHECKING:
    from .Topic import Topic


class TagType(str, Enum):
    KEYWORD = "keyword"
    SPECIALITY = "speciality"
    TECHNOLOGY = "technology"

    
class TopicTag(Base):
    __tablename__ = "topic_tag"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    label: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    type: Mapped[TagType] = mapped_column(SAEnum(TagType), nullable=False)

    # simple FK — tag belongs to one topic
    topic_id: Mapped[int] = mapped_column(Integer, ForeignKey("topics.id" , ondelete="CASCADE"), nullable=False)

    # relationship back to topic
    topic: Mapped["Topic"] = relationship("Topic", back_populates="tags")