from sqlalchemy.orm import Session

from app.models.participant import QuestionnaireResponse


def submit_questionnaire(
    db: Session,
    session_id: int,
    study_key: str,
    instrument_key: str,
    response_payload: dict,
) -> dict:
    record = QuestionnaireResponse(
        session_id=session_id,
        study_key=study_key,
        instrument_key=instrument_key,
        response_payload=response_payload,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "instrument_key": record.instrument_key,
        "completed_at": record.completed_at,
    }
