import datetime
from sqlalchemy.orm import Session

from app.models.participant import (
    Participant,
    ProlificLink,
    StudySession,
    CompletionRecord,
)
from app.core.security import generate_participant_code, generate_completion_code
from app.studies import get_study_config


def create_participant_and_session(
    db: Session,
    study_key: str,
    prolific_id: str | None = None,
) -> dict:
    config = get_study_config(study_key)
    study_version = config.version if config else None

    participant = Participant(public_participant_code=generate_participant_code())
    db.add(participant)
    db.flush()

    if prolific_id:
        link = ProlificLink(participant_id=participant.id, prolific_id=prolific_id)
        db.add(link)

    session = StudySession(
        participant_id=participant.id,
        study_key=study_key,
        session_status="started",
        current_step="welcome",
        study_version=study_version,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    db.refresh(participant)

    return {
        "session_id": session.id,
        "participant_code": participant.public_participant_code,
        "study_key": session.study_key,
        "session_status": session.session_status,
        "current_step": session.current_step,
        "started_at": session.started_at,
        "study_version": session.study_version,
    }


def get_session(db: Session, session_id: int) -> dict | None:
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        return None
    participant = db.query(Participant).filter(Participant.id == session.participant_id).first()
    return {
        "session_id": session.id,
        "participant_code": participant.public_participant_code if participant else "",
        "study_key": session.study_key,
        "session_status": session.session_status,
        "current_step": session.current_step,
        "started_at": session.started_at,
        "study_version": session.study_version,
    }


def update_session_step(db: Session, session_id: int, step: str) -> dict | None:
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        return None
    session.current_step = step
    db.commit()
    db.refresh(session)
    return get_session(db, session_id)


def finalize_session(db: Session, session_id: int) -> dict | None:
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        return None

    existing = db.query(CompletionRecord).filter(CompletionRecord.session_id == session_id).first()
    if existing:
        return {
            "completion_code": existing.completion_code,
            "completed_at": existing.completed_at,
        }

    now = datetime.datetime.utcnow()
    code = generate_completion_code(session.study_key)

    session.session_status = "completed"
    session.ended_at = now
    session.current_step = "complete"

    record = CompletionRecord(
        session_id=session_id,
        completion_code=code,
        completed_at=now,
    )
    db.add(record)
    db.commit()

    return {
        "completion_code": code,
        "completed_at": now,
    }
