import uuid

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app_server.database.base import Base, checked_text_enum
from app_server.jobs.enums import JobStatus, RiskOverride


class UserJob(Base):
    __tablename__ = "user_jobs"

    job_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("jobs.id", ondelete="RESTRICT"), unique=True
    )
    status: Mapped[JobStatus] = mapped_column(
        checked_text_enum(JobStatus, "status_values"),
        default=JobStatus.NEW,
        server_default=JobStatus.NEW.value,
    )
    notes: Mapped[str | None]
    risk_override: Mapped[RiskOverride | None] = mapped_column(
        checked_text_enum(RiskOverride, "risk_override_values")
    )
