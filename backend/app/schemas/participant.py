from pydantic import BaseModel
from typing import Any
from datetime import datetime


# --- Request schemas ---

class SessionCreate(BaseModel):
    study_key: str
    prolific_id: str | None = None


class ConsentSubmit(BaseModel):
    consent_version: str


class EligibilitySubmit(BaseModel):
    age_18_or_older: bool
    english_fluent: bool


class ProlificIdSubmit(BaseModel):
    prolific_id: str


class ComprehensionCheckSubmit(BaseModel):
    study_key: str
    answers: dict[str, str]


class TrialEventSubmit(BaseModel):
    study_key: str
    block_number: int
    trial_number: int
    event_type: str
    event_payload: dict[str, Any] | None = None


class TrialBatchSubmit(BaseModel):
    events: list[TrialEventSubmit]


class QuestionnaireSubmit(BaseModel):
    study_key: str
    instrument_key: str
    response_payload: dict[str, Any]


class SessionStepUpdate(BaseModel):
    current_step: str


# --- Response schemas ---

class SessionResponse(BaseModel):
    session_id: int
    participant_code: str
    study_key: str
    session_status: str
    current_step: str
    started_at: datetime
    study_version: str | None = None

    class Config:
        from_attributes = True


class EligibilityResponse(BaseModel):
    eligible: bool


class ConditionAssignmentResponse(BaseModel):
    assignment_payload: dict[str, Any]
    randomization_seed: str | None = None


class ComprehensionResult(BaseModel):
    passed: bool
    correct_count: int
    total_count: int
    feedback: dict[str, bool] | None = None


class CompletionResponse(BaseModel):
    completion_code: str
    completed_at: datetime


class TrialEventResponse(BaseModel):
    id: int
    block_number: int
    trial_number: int
    event_type: str
    event_payload: dict[str, Any] | None = None
    recorded_at: datetime

    class Config:
        from_attributes = True
