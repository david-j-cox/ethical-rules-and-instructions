from sqlalchemy.orm import Session

from app.models.participant import TrialEvent
from app.schemas.participant import TrialEventSubmit


def log_trial_event(db: Session, session_id: int, event: TrialEventSubmit) -> dict:
    record = TrialEvent(
        session_id=session_id,
        study_key=event.study_key,
        block_number=event.block_number,
        trial_number=event.trial_number,
        event_type=event.event_type,
        event_payload=event.event_payload,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {"id": record.id, "recorded_at": record.recorded_at}


def log_trial_batch(
    db: Session, session_id: int, events: list[TrialEventSubmit]
) -> list[dict]:
    results = []
    for event in events:
        record = TrialEvent(
            session_id=session_id,
            study_key=event.study_key,
            block_number=event.block_number,
            trial_number=event.trial_number,
            event_type=event.event_type,
            event_payload=event.event_payload,
        )
        db.add(record)
        results.append(record)
    db.commit()
    return [{"id": r.id, "recorded_at": r.recorded_at} for r in results]


def get_trial_events(db: Session, session_id: int) -> list[dict]:
    events = (
        db.query(TrialEvent)
        .filter(TrialEvent.session_id == session_id)
        .order_by(TrialEvent.block_number, TrialEvent.trial_number)
        .all()
    )
    return [
        {
            "id": e.id,
            "block_number": e.block_number,
            "trial_number": e.trial_number,
            "event_type": e.event_type,
            "event_payload": e.event_payload,
            "recorded_at": e.recorded_at,
        }
        for e in events
    ]
