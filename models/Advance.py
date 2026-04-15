from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import String, Integer, DateTime , Float , ForeignKey , Boolean , Text , CheckConstraint
from datetime import datetime , date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.Management import Management

class Advance(Base):
    __tablename__ = "advances"
    id: Mapped[int] = mapped_column(primary_key=True , index=True , autoincrement=True)
    managementId: Mapped[int] = mapped_column(Integer, ForeignKey("managements.id"))

    remark: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    docUrl: Mapped[int | None] = mapped_column(Integer , ForeignKey("documents.id")  , nullable=True)

    analyseProgress: Mapped[float] = mapped_column(Float , default=0.0 )

    conceptionProgress: Mapped[float] = mapped_column(Float , default=0.0 )

    implementationProgress: Mapped[float] = mapped_column(Float , default=0.0 )

    maintenanceProgress: Mapped[float] = mapped_column(Float , default=0.0 )
    


    #relationships
    document: Mapped["Document"] = relationship("Document" , foreign_keys=[docUrl])
    management: Mapped["Management"] = relationship("Management", foreign_keys=[managementId])


    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now )

    __table_args__ = (
        CheckConstraint('analyseProgress >= 0 AND analyseProgress <= 100.0', name='check_analyseProgress_range'),
        CheckConstraint('conceptionProgress >= 0 AND conceptionProgress <= 100.0', name='check_conceptionProgress_range'),
        CheckConstraint('implementationProgress >= 0 AND implementationProgress <= 100.0', name='check_implementationProgress_range'),
        CheckConstraint('maintenanceProgress >= 0 AND maintenanceProgress <= 100.0', name='check_maintenanceProgress_range'),
    )

    