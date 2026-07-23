import uuid
from datetime import datetime
from sqlalchemy import String, Text, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.models.base import Base, TimestampMixin
from app.models.enums import ICPSource

class ICP(Base, TimestampMixin):
    __tablename__ = "icps"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    # One ICP per Project — enforced at DB level via unique constraint
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, unique=True
    )

    # Core categorical fields
    industry: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[str] = mapped_column(String(255), nullable=False)
    company_size: Mapped[str | None] = mapped_column(String(100), nullable=True)
    business_model: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Rich text fields
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    value_proposition: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Structured JSONB fields — populated by Gemini
    pain_points: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    target_personas: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    key_verticals: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    buying_triggers: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)

    # Relationships
    project: Mapped["Project"] = relationship(  # type: ignore[name-defined]
        "Project", back_populates="icp"
    )

class ICPHistory(Base):
    """
    Immutable audit log of every AI-generated and user-edited ICP state.
    Used for reviewing how the human changed the AI output.
    """
    __tablename__ = "icp_history"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    source: Mapped[str] = mapped_column(String(50), nullable=False)  # ICPSource enum value
    icp_data: Mapped[dict] = mapped_column(JSONB, nullable=False)    # full snapshot of the ICP fields
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
