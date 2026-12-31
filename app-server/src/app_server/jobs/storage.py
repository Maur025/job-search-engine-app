import uuid
from dataclasses import asdict, dataclass
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

from app_server.jobs.enums import Modality, SalaryPeriod
from app_server.jobs.models import Job


@dataclass(frozen=True, kw_only=True)
class JobData:
    """A job offer as its source publishes it."""

    source_id: uuid.UUID
    external_id: str
    title: str
    url: str
    description: str | None = None
    company: str | None = None
    location: str | None = None
    country: str | None = None
    modality: Modality | None = None
    area: str | None = None
    salary_min: Decimal | None = None
    salary_max: Decimal | None = None
    salary_currency: str | None = None
    salary_period: SalaryPeriod | None = None
    language: str | None = None
    deadline: date | None = None
    published_at: datetime | None = None


def save_job(session: Session, job_data: JobData, seen_at: datetime) -> Job:
    """Inserts or updates a job offer. The caller commits the transaction."""
    job = session.scalar(
        select(Job).where(
            Job.source_id == job_data.source_id,
            Job.external_id == job_data.external_id,
        )
    )

    if job is None:
        job = Job(**asdict(job_data), first_seen_at=seen_at, last_seen_at=seen_at)
        session.add(job)
    else:
        _update_job(job, job_data, seen_at)

    session.flush()
    return job


def _update_job(job: Job, job_data: JobData, seen_at: datetime) -> None:
    changed_fields = {
        field_name: new_value
        for field_name, new_value in asdict(job_data).items()
        if getattr(job, field_name) != new_value
    }
    for field_name, new_value in changed_fields.items():
        setattr(job, field_name, new_value)

    job.last_seen_at = seen_at

    if not changed_fields:
        # Writing the current value back keeps `onupdate` from replacing it:
        # seeing an unchanged offer again is not a modification.
        flag_modified(job, "updated_at")
