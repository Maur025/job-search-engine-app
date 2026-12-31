import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app_server.database.base import Base, checked_text_enum
from app_server.database.types import UtcDateTime
from app_server.jobs.enums import Modality, SalaryPeriod


class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (
        UniqueConstraint("source_id", "external_id"),
        CheckConstraint("salary_min >= 0", name="salary_min_not_negative"),
        CheckConstraint("salary_max >= 0", name="salary_max_not_negative"),
        CheckConstraint("salary_min <= salary_max", name="salary_range"),
    )

    source_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sources.id", ondelete="RESTRICT")
    )
    external_id: Mapped[str]
    title: Mapped[str]
    url: Mapped[str]
    description: Mapped[str | None]
    company: Mapped[str | None]
    location: Mapped[str | None]
    country: Mapped[str | None]
    modality: Mapped[Modality | None] = mapped_column(
        checked_text_enum(Modality, "modality_values")
    )
    area: Mapped[str | None]
    salary_min: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    salary_max: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    salary_currency: Mapped[str | None]
    salary_period: Mapped[SalaryPeriod | None] = mapped_column(
        checked_text_enum(SalaryPeriod, "salary_period_values")
    )
    language: Mapped[str | None]
    deadline: Mapped[date | None]
    published_at: Mapped[datetime | None] = mapped_column(UtcDateTime, index=True)
    first_seen_at: Mapped[datetime] = mapped_column(UtcDateTime)
    last_seen_at: Mapped[datetime] = mapped_column(UtcDateTime, index=True)
