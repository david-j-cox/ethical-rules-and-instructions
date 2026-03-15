from sqlalchemy.orm import Session

from app.models.participant import (
    StudySession,
    Participant,
    ConditionAssignment,
    TrialEvent,
    QuestionnaireResponse,
    CompletionRecord,
)


def export_sessions(db: Session, study_key: str) -> list[dict]:
    rows = (
        db.query(StudySession, Participant)
        .join(Participant, StudySession.participant_id == Participant.id)
        .filter(StudySession.study_key == study_key)
        .all()
    )
    return [
        {
            "session_id": s.id,
            "participant_code": p.public_participant_code,
            "study_key": s.study_key,
            "session_status": s.session_status,
            "started_at": str(s.started_at) if s.started_at else None,
            "ended_at": str(s.ended_at) if s.ended_at else None,
            "current_step": s.current_step,
            "study_version": s.study_version,
        }
        for s, p in rows
    ]


def export_trial_events(db: Session, study_key: str) -> list[dict]:
    rows = (
        db.query(TrialEvent, StudySession, Participant)
        .join(StudySession, TrialEvent.session_id == StudySession.id)
        .join(Participant, StudySession.participant_id == Participant.id)
        .filter(TrialEvent.study_key == study_key)
        .order_by(TrialEvent.session_id, TrialEvent.block_number, TrialEvent.trial_number)
        .all()
    )
    return [
        {
            "trial_id": t.id,
            "session_id": t.session_id,
            "participant_code": p.public_participant_code,
            "study_key": t.study_key,
            "block_number": t.block_number,
            "trial_number": t.trial_number,
            "event_type": t.event_type,
            "event_payload": t.event_payload,
            "recorded_at": str(t.recorded_at) if t.recorded_at else None,
        }
        for t, s, p in rows
    ]


def export_questionnaires(db: Session, study_key: str) -> list[dict]:
    rows = (
        db.query(QuestionnaireResponse, StudySession, Participant)
        .join(StudySession, QuestionnaireResponse.session_id == StudySession.id)
        .join(Participant, StudySession.participant_id == Participant.id)
        .filter(QuestionnaireResponse.study_key == study_key)
        .all()
    )
    return [
        {
            "response_id": q.id,
            "session_id": q.session_id,
            "participant_code": p.public_participant_code,
            "study_key": q.study_key,
            "instrument_key": q.instrument_key,
            "response_payload": q.response_payload,
            "completed_at": str(q.completed_at) if q.completed_at else None,
        }
        for q, s, p in rows
    ]


def export_condition_assignments(db: Session, study_key: str) -> list[dict]:
    rows = (
        db.query(ConditionAssignment, StudySession, Participant)
        .join(StudySession, ConditionAssignment.session_id == StudySession.id)
        .join(Participant, StudySession.participant_id == Participant.id)
        .filter(ConditionAssignment.study_key == study_key)
        .all()
    )
    return [
        {
            "assignment_id": a.id,
            "session_id": a.session_id,
            "participant_code": p.public_participant_code,
            "study_key": a.study_key,
            "assignment_payload": a.assignment_payload,
            "assigned_at": str(a.assigned_at) if a.assigned_at else None,
            "randomization_seed": a.randomization_seed,
        }
        for a, s, p in rows
    ]


def generate_data_dictionary() -> list[dict]:
    return [
        {"table": "sessions", "column": "session_id", "type": "integer", "description": "Unique session identifier"},
        {"table": "sessions", "column": "participant_code", "type": "string", "description": "Anonymous participant code (no PII)"},
        {"table": "sessions", "column": "study_key", "type": "string", "description": "Study identifier"},
        {"table": "sessions", "column": "session_status", "type": "string", "description": "Session status: started, completed, abandoned"},
        {"table": "sessions", "column": "started_at", "type": "datetime", "description": "Session start timestamp"},
        {"table": "sessions", "column": "ended_at", "type": "datetime", "description": "Session end timestamp"},
        {"table": "sessions", "column": "current_step", "type": "string", "description": "Last recorded step in study flow"},
        {"table": "sessions", "column": "study_version", "type": "string", "description": "Version of study config at time of session"},
        {"table": "trials", "column": "trial_id", "type": "integer", "description": "Unique trial event identifier"},
        {"table": "trials", "column": "session_id", "type": "integer", "description": "FK to session"},
        {"table": "trials", "column": "participant_code", "type": "string", "description": "Anonymous participant code"},
        {"table": "trials", "column": "block_number", "type": "integer", "description": "Block index (0-based)"},
        {"table": "trials", "column": "trial_number", "type": "integer", "description": "Trial index within block (0-based)"},
        {"table": "trials", "column": "event_type", "type": "string", "description": "Type of trial event (e.g., response, stimulus)"},
        {"table": "trials", "column": "event_payload", "type": "json", "description": "Trial-specific data (stimulus, response, RT, etc.)"},
        {"table": "trials", "column": "recorded_at", "type": "datetime", "description": "Server-side timestamp of event recording"},
        {"table": "questionnaires", "column": "response_id", "type": "integer", "description": "Unique questionnaire response ID"},
        {"table": "questionnaires", "column": "instrument_key", "type": "string", "description": "Questionnaire instrument identifier"},
        {"table": "questionnaires", "column": "response_payload", "type": "json", "description": "Full questionnaire response data"},
        {"table": "questionnaires", "column": "completed_at", "type": "datetime", "description": "Timestamp of questionnaire submission"},
        {"table": "assignments", "column": "assignment_id", "type": "integer", "description": "Unique assignment ID"},
        {"table": "assignments", "column": "assignment_payload", "type": "json", "description": "Condition assignment details"},
        {"table": "assignments", "column": "randomization_seed", "type": "string", "description": "Deterministic seed used for assignment"},
    ]
