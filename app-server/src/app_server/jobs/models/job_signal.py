import uuid

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app_server.database.base import Base


class JobSignal(Base):
    __tablename__ = "job_signals"
    __table_args__ = (
        UniqueConstraint("job_id", "code"),
        CheckConstraint("points >= 0", name="points_not_negative"),
    )

    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id", ondelete="CASCADE"))
    code: Mapped[str]
    points: Mapped[int]
    reason: Mapped[str]
    excerpt: Mapped[str | None]
