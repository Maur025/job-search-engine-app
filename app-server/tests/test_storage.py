from dataclasses import replace
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app_server.jobs.enums import JobStatus
from app_server.jobs.models import Job, UserJob
from app_server.jobs.storage import JobData, save_job


def test_inserts_a_new_offer(
    session: Session, job_data: JobData, seen_at: datetime
) -> None:
    job = save_job(session, job_data, seen_at)
    session.commit()

    assert job.title == job_data.title
    assert job.first_seen_at == seen_at
    assert job.last_seen_at == seen_at


def test_updates_an_offer_without_duplicating_it(
    session: Session, job_data: JobData, seen_at: datetime
) -> None:
    original = save_job(session, job_data, seen_at)
    user_job = UserJob(job_id=original.id, status=JobStatus.APPLIED, notes="Keep me")
    session.add(user_job)
    session.commit()
    original_values = (original.id, original.created_at, original.first_seen_at)
    original_updated_at = original.updated_at
    later = seen_at + timedelta(days=1)

    job = save_job(session, replace(job_data, title="New title", company=None), later)
    session.commit()

    assert session.scalar(select(func.count()).select_from(Job)) == 1
    assert (job.title, job.company, job.last_seen_at) == ("New title", None, later)
    assert (job.id, job.created_at, job.first_seen_at) == original_values
    assert job.updated_at > original_updated_at
    assert (user_job.status, user_job.notes) == (JobStatus.APPLIED, "Keep me")


def test_seeing_an_unchanged_offer_keeps_updated_at(
    session: Session, job_data: JobData, seen_at: datetime
) -> None:
    original_updated_at = save_job(session, job_data, seen_at).updated_at
    session.commit()
    later = seen_at + timedelta(days=1)

    job = save_job(session, job_data, later)
    session.commit()

    assert job.updated_at == original_updated_at
    assert job.last_seen_at == later


def test_does_not_commit_the_transaction(
    session: Session, job_data: JobData, seen_at: datetime
) -> None:
    save_job(session, job_data, seen_at)
    session.rollback()

    assert session.scalar(select(func.count()).select_from(Job)) == 0
