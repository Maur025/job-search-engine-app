from dataclasses import asdict
from datetime import UTC, datetime, timedelta, timezone
from enum import StrEnum

import pytest
from sqlalchemy import delete, func, select, text
from sqlalchemy.exc import IntegrityError, StatementError
from sqlalchemy.orm import Session

from app_server.jobs.enums import JobStatus, Modality, RiskOverride, SalaryPeriod
from app_server.jobs.models import Job, JobSignal, Source, UserJob
from app_server.jobs.storage import JobData, save_job


@pytest.fixture
def job(session: Session, job_data: JobData, seen_at: datetime) -> Job:
    job = save_job(session, job_data, seen_at)
    session.commit()
    return job


@pytest.fixture
def user_job(session: Session, job: Job) -> UserJob:
    user_job = UserJob(job_id=job.id)
    session.add(user_job)
    session.commit()
    return user_job


CLOSED_COLUMNS = [
    ("jobs", "modality", Modality),
    ("jobs", "salary_period", SalaryPeriod),
    ("user_jobs", "status", JobStatus),
    ("user_jobs", "risk_override", RiskOverride),
]


@pytest.mark.parametrize(("table", "column", "enum_class"), CLOSED_COLUMNS)
def test_closed_columns_accept_only_listed_values(
    session: Session,
    user_job: UserJob,
    table: str,
    column: str,
    enum_class: type[StrEnum],
) -> None:
    update = text(f"UPDATE {table} SET {column} = :value")

    for member in enum_class:
        session.execute(update, {"value": member.value})

    with pytest.raises(IntegrityError, match="CHECK"):
        session.execute(update, {"value": "unknown"})


@pytest.mark.parametrize(
    "assignment",
    ["salary_min = -1", "salary_max = -1", "salary_min = 2, salary_max = 1"],
)
def test_rejects_invalid_salaries(session: Session, job: Job, assignment: str) -> None:
    with pytest.raises(IntegrityError, match="CHECK"):
        session.execute(text(f"UPDATE jobs SET {assignment}"))


def test_rejects_negative_signal_points(session: Session, job: Job) -> None:
    session.add(JobSignal(job_id=job.id, code="code", points=-1, reason="reason"))

    with pytest.raises(IntegrityError, match="CHECK"):
        session.flush()


def test_rejects_a_repeated_offer_of_a_source(
    session: Session, job: Job, job_data: JobData, seen_at: datetime
) -> None:
    session.add(Job(**asdict(job_data), first_seen_at=seen_at, last_seen_at=seen_at))

    with pytest.raises(IntegrityError, match="UNIQUE"):
        session.flush()


def test_rejects_an_unknown_source(session: Session, job: Job) -> None:
    with pytest.raises(IntegrityError, match="FOREIGN KEY"):
        session.execute(text("UPDATE jobs SET source_id = 'unknown'"))


def test_rejects_deleting_a_source_with_jobs(session: Session, job: Job) -> None:
    with pytest.raises(IntegrityError, match="FOREIGN KEY"):
        session.execute(delete(Source))


def test_rejects_deleting_a_job_with_user_data(
    session: Session, user_job: UserJob
) -> None:
    with pytest.raises(IntegrityError, match="FOREIGN KEY"):
        session.execute(delete(Job))


def test_deleting_a_job_deletes_its_signals(session: Session, job: Job) -> None:
    session.add(JobSignal(job_id=job.id, code="code", points=1, reason="reason"))
    session.flush()

    session.execute(delete(Job))

    assert session.scalar(select(func.count()).select_from(JobSignal)) == 0


def test_user_job_status_is_new_by_default(user_job: UserJob) -> None:
    assert user_job.status == JobStatus.NEW


def test_primary_keys_are_uuid_version_7(
    session: Session, source: Source, user_job: UserJob, job: Job
) -> None:
    signal = JobSignal(job_id=job.id, code="code", points=1, reason="reason")
    session.add(signal)
    session.flush()

    assert {row.id.version for row in (source, job, user_job, signal)} == {7}


def test_datetimes_are_returned_in_utc(session: Session, job: Job) -> None:
    la_paz = timezone(timedelta(hours=-4))
    job.published_at = datetime(2026, 1, 1, 8, tzinfo=la_paz)
    session.commit()

    published_at = job.published_at
    assert published_at is not None
    assert published_at == datetime(2026, 1, 1, 12, tzinfo=UTC)
    assert published_at.tzinfo == UTC


def test_rejects_datetimes_without_timezone(session: Session, job: Job) -> None:
    job.published_at = datetime(2026, 1, 1)

    with pytest.raises(StatementError, match="timezone"):
        session.flush()
