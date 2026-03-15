"""
Study-specific API endpoints for instruction_following_conflict_v1.

Provides endpoints for:
- Fetching the generated trial schedule (after condition assignment)
- Server-side feedback resolution
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Any

from app.db.session import get_db
from app.models.participant import ConditionAssignment, StudySession
from app.studies import get_study_config
from app.studies.ifc_schedule import (
    generate_schedule,
    resolve_feedback,
    get_counterbalanced_instructed_option,
)
import random

STUDY_KEY = "instruction_following_conflict_v1"

router = APIRouter(prefix="/api/studies/ifc", tags=["ifc_study"])


class ScheduleResponse(BaseModel):
    instructed_option: str
    alternative_option: str
    condition: str
    blocks: list[dict[str, Any]]
    point_value: int
    feedback_duration_ms: int
    iti_duration_ms: int
    instruction_text: str
    option_labels: dict[str, str]


class FeedbackRequest(BaseModel):
    session_id: int
    chosen_option: str
    block_number: int
    trial_number: int


class FeedbackResponse(BaseModel):
    feedback_earned: bool
    points_awarded: int
    reinforcement_probability: float


@router.get("/schedule/{session_id}", response_model=ScheduleResponse)
def get_trial_schedule(session_id: int, db: Session = Depends(get_db)):
    """Fetch the full pre-generated trial schedule for this session."""
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session or session.study_key != STUDY_KEY:
        raise HTTPException(status_code=404, detail="Session not found for this study")

    assignment = (
        db.query(ConditionAssignment)
        .filter(ConditionAssignment.session_id == session_id)
        .first()
    )
    if not assignment:
        raise HTTPException(status_code=400, detail="Condition not yet assigned")

    config = get_study_config(STUDY_KEY)
    if not config:
        raise HTTPException(status_code=500, detail="Study config not found")

    condition = assignment.assignment_payload.get("condition", "consistent")
    seed = assignment.randomization_seed or str(session_id)

    instructed_option = assignment.assignment_payload.get(
        "instructed_option",
        get_counterbalanced_instructed_option(seed),
    )
    alt_option = "B" if instructed_option == "A" else "A"

    schedules_config = config.metadata.get("schedules", {})
    blocks = generate_schedule(
        condition=condition,
        instructed_option=instructed_option,
        schedules_config=schedules_config,
        blocks_config=config.blocks_config,
        seed=seed,
    )

    option_labels = config.metadata.get("option_labels", {"A": "Option A", "B": "Option B"})
    instruction_text = config.metadata.get("instruction_text", "")

    # Rewrite instruction text if instructed option is B
    if instructed_option == "B":
        instruction_text = instruction_text.replace("Option A", "Option B")

    return ScheduleResponse(
        instructed_option=instructed_option,
        alternative_option=alt_option,
        condition=condition,
        blocks=blocks,
        point_value=config.metadata.get("point_value", 10),
        feedback_duration_ms=config.metadata.get("feedback_duration_ms", 1000),
        iti_duration_ms=config.metadata.get("iti_duration_ms", 500),
        instruction_text=instruction_text,
        option_labels=option_labels,
    )


@router.post("/feedback", response_model=FeedbackResponse)
def get_feedback(req: FeedbackRequest, db: Session = Depends(get_db)):
    """Resolve probabilistic feedback for a single trial server-side."""
    session = db.query(StudySession).filter(StudySession.id == req.session_id).first()
    if not session or session.study_key != STUDY_KEY:
        raise HTTPException(status_code=404, detail="Session not found")

    assignment = (
        db.query(ConditionAssignment)
        .filter(ConditionAssignment.session_id == req.session_id)
        .first()
    )
    if not assignment:
        raise HTTPException(status_code=400, detail="Condition not assigned")

    config = get_study_config(STUDY_KEY)
    seed = assignment.randomization_seed or str(req.session_id)
    condition = assignment.assignment_payload.get("condition", "consistent")
    instructed_option = assignment.assignment_payload.get(
        "instructed_option",
        get_counterbalanced_instructed_option(seed),
    )

    schedules_config = config.metadata.get("schedules", {})
    blocks = generate_schedule(
        condition=condition,
        instructed_option=instructed_option,
        schedules_config=schedules_config,
        blocks_config=config.blocks_config,
        seed=seed,
    )

    # Find the trial
    if req.block_number >= len(blocks):
        raise HTTPException(status_code=400, detail="Invalid block number")
    block = blocks[req.block_number]
    if req.trial_number >= len(block["trials"]):
        raise HTTPException(status_code=400, detail="Invalid trial number")

    trial = block["trials"][req.trial_number]

    # Use a deterministic seed for this specific trial's feedback
    trial_seed = f"{seed}-{req.block_number}-{req.trial_number}"
    rng = random.Random(trial_seed)

    result = resolve_feedback(
        chosen_option=req.chosen_option,
        instructed_option=instructed_option,
        instructed_prob=trial["instructed_prob"],
        alternative_prob=trial["alternative_prob"],
        point_value=config.metadata.get("point_value", 10),
        rng=rng,
    )

    return FeedbackResponse(**result)
