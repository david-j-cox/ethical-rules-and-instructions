from sqlalchemy.orm import Session

from app.models.participant import EligibilityRecord, StudySession


def submit_eligibility(
    db: Session,
    session_id: int,
    age_18_or_older: bool,
    english_fluent: bool,
) -> dict:
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        raise ValueError("Session not found")

    eligible = age_18_or_older and english_fluent

    record = EligibilityRecord(
        participant_id=session.participant_id,
        age_18_or_older=age_18_or_older,
        english_fluent=english_fluent,
        eligible=eligible,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {"eligible": eligible}
