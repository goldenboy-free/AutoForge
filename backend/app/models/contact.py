import uuid

from sqlalchemy import String, ForeignKey, Float, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.models.base import Base, TimestampMixin


class Contact(Base, TimestampMixin):
    __tablename__ = "contacts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    lead_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("leads.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    name: Mapped[str] = mapped_column(String(255))
    title: Mapped[str] = mapped_column(String(255))
    email: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    linkedin_url: Mapped[str | None] = mapped_column(String(500), nullable=True, index=True)

    confidence: Mapped[float] = mapped_column(Float)

    source: Mapped[str] = mapped_column(String(100))

    lead: Mapped["Lead"] = relationship(
        back_populates="contacts",
        # Deliberately NOT eager-loaded: Lead.contacts already uses lazy="selectin",
        # so eager-loading the reverse side too would create a cyclic eager-load
        # (every contact fetch re-triggers a leads query, which re-triggers a contacts
        # query). Nothing currently reads Contact.lead; lazy="raise" fails fast if
        # that changes instead of silently reintroducing the cycle.
        lazy="raise",
    )

    __table_args__ = (
        # DB-level backstop for the app-level dedup check in ContactRepository.exists().
        # Prevents duplicate contacts for the same lead under concurrent discovery calls.
        Index(
            "ix_contacts_lead_email_unique",
            lead_id, email,
            unique=True,
            postgresql_where=email.isnot(None),
        ),
        Index(
            "ix_contacts_lead_linkedin_unique",
            lead_id, linkedin_url,
            unique=True,
            postgresql_where=linkedin_url.isnot(None),
        ),
    )
