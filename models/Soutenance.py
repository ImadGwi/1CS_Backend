from db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, Text, ForeignKey, func
from datetime import datetime
from enum import Enum
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from models.DemandeAvancement import DemandeAvancement
    from models.Group import Group
    from models.MembreJury import MembreJury
    from models.ReservationSalle import ReservationSalle
    from models.ConfirmationDisponibilite import ConfirmationDisponibilite
    from models.Notification import Notification


class StatutSoutenance(str, Enum):
    EN_PREPARATION = "en_preparation"
    CONFIRMEE      = "confirmee"
    ANNULEE        = "annulee"
    REPORTEE       = "reportee"
    TERMINEE       = "terminee"


class Soutenance(Base):
    __tablename__ = "soutenances"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )

    # Lien vers la demande d'origine
    demandeId: Mapped[int] = mapped_column(
        Integer, ForeignKey("demandes_avancement.id"),
        unique=True, nullable=False
    )

    # Lien vers le groupe
    groupeId: Mapped[int] = mapped_column(
        Integer, ForeignKey("groups.id"), nullable=False
    )

    # Rempli après planification
    dateSoutenance: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )
    heureDebut: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )
    heureFin: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    statut: Mapped[StatutSoutenance] = mapped_column(
        String(25), default=StatutSoutenance.EN_PREPARATION
    )

    # Rempli si annulée ou reportée
    raisonAnnulation: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )
    nouvelleDateProposee: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    createdAt: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updatedAt: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relations
    demande: Mapped["DemandeAvancement"] = relationship(
        "DemandeAvancement", back_populates="soutenance"
    )
    groupe: Mapped["Group"] = relationship(
        "Group", foreign_keys=[groupeId]
    )
    jury: Mapped[List["MembreJury"]] = relationship(
        "MembreJury", back_populates="soutenance"
    )
    reservation: Mapped["ReservationSalle"] = relationship(
        "ReservationSalle", back_populates="soutenance", uselist=False
    )
    confirmations: Mapped[List["ConfirmationDisponibilite"]] = relationship(
        "ConfirmationDisponibilite", back_populates="soutenance"
    )
    notifications: Mapped[List["Notification"]] = relationship(
        "Notification", back_populates="soutenance"
    )
