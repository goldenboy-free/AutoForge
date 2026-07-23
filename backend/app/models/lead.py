import uuid
from datetime import datetime
from sqlalchemy import String, Text, Integer, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.models.base import Base, TimestampMixin


class Lead(Base, TimestampMixin):
    __tablename__ = "leads"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # ── Raw ingestion fields ──────────────────────────────────────────
    # Minimal data required to submit a lead for qualification
    website: Mapped[str] = mapped_column(String(500), nullable=False)
    company: Mapped[str] = mapped_column(String(255), nullable=False)

    # ── Research fields — populated by ResearchService ────────────────
    industry: Mapped[str | None] = mapped_column(String(255), nullable=True)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    employee_count: Mapped[str | None] = mapped_column(String(100), nullable=True)
    funding_stage: Mapped[str | None] = mapped_column(String(100), nullable=True)  # future: Crunchbase
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    services: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    pain_points: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    tech_stack: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    email_angle: Mapped[str | None] = mapped_column(Text, nullable=True)

    # ── Qualification fields — populated by QualificationService ──────
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)           # 0-100; NULL = unqualified
    score_reason: Mapped[str | None] = mapped_column(Text, nullable=True)       # LLM plain-English justification
    priority: Mapped[str | None] = mapped_column(String(10), nullable=True)     # HIGH / MEDIUM / LOW
    qualification_signals: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # per-dimension breakdown

    # ── Contact Discovery fields ──────────────────────────────────────
    contact_discovered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    project: Mapped["Project"] = relationship(  # type: ignore[name-defined]
        "Project", back_populates="leads"
    )
    contacts: Mapped[list["Contact"]] = relationship(  # type: ignore[name-defined]
        back_populates="lead",
        cascade="all, delete-orphan",
        # lazy="raise": nothing currently reads Lead.contacts (LeadRead doesn't
        # surface it) and eager-loading it on every lead fetch is wasted work.
        # Use selectinload(Lead.contacts) explicitly if/when an endpoint needs it.
        lazy="raise",
    )
