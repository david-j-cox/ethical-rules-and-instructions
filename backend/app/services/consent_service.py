from sqlalchemy.orm import Session

from app.models.participant import ConsentRecord, StudySession


def submit_consent(db: Session, session_id: int, consent_version: str) -> dict:
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        raise ValueError("Session not found")

    record = ConsentRecord(
        participant_id=session.participant_id,
        consent_version=consent_version,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "consent_version": record.consent_version,
        "consented_at": record.consented_at,
    }
