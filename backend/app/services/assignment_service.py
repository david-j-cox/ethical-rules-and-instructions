import hashlib
import random
from sqlalchemy.orm import Session

from app.models.participant import ConditionAssignment, StudySession
from app.studies import get_study_config
from app.studies.ifc_schedule import get_counterbalanced_instructed_option


def assign_condition(db: Session, session_id: int) -> dict:
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        raise ValueError("Session not found")

    existing = (
        db.query(ConditionAssignment)
        .filter(ConditionAssignment.session_id == session_id)
        .first()
    )
    if existing:
        return {
            "assignment_payload": existing.assignment_payload,
            "randomization_seed": existing.randomization_seed,
        }

    config = get_study_config(session.study_key)
    rules = config.condition_assignment_rules if config else {}

    seed = hashlib.sha256(f"{session_id}-{session.study_key}".encode()).hexdigest()
    rng = random.Random(seed)

    mode = rules.get("mode", "between_subject")
    conditions = rules.get("conditions", ["control", "treatment"])

    if mode == "between_subject":
        chosen = rng.choice(conditions)
        payload = {"condition": chosen, "mode": "between_subject"}
    elif mode == "within_subject":
        order = list(conditions)
        rng.shuffle(order)
        payload = {"block_order": order, "mode": "within_subject"}
    else:
        chosen = rng.choice(conditions)
        payload = {"condition": chosen, "mode": mode}

    # Handle counterbalancing of instructed option
    if rules.get("counterbalance_instructed_option"):
        instructed = get_counterbalanced_instructed_option(seed)
        payload["instructed_option"] = instructed

    assignment = ConditionAssignment(
        session_id=session_id,
        study_key=session.study_key,
        assignment_payload=payload,
        randomization_seed=seed,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)

    return {
        "assignment_payload": assignment.assignment_payload,
        "randomization_seed": assignment.randomization_seed,
    }
