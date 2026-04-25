from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, Boolean, func
from datetime import datetime
from enum import Enum
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from models.ReservationSalle import ReservationSalle


class SalleStatut(str, Enum):
    DISPONIBLE  = "disponible"
    RESERVEE    = "reservee"
    MAINTENANCE = "maintenance"


class Salle(Base):
    __tablename__ = "salles"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )
    nom: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    capacite: Mapped[int] = mapped_column(Integer, nullable=False)
    batiment: Mapped[str | None] = mapped_column(String(100), nullable=True)
    statut: Mapped[SalleStatut] = mapped_column(
        String(20), default=SalleStatut.DISPONIBLE
    )

    createdAt: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updatedAt: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    reservations: Mapped[List["ReservationSalle"]] = relationship(
        "ReservationSalle", back_populates="salle"
    )
