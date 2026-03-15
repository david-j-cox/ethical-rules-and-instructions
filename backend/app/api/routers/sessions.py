from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.participant import (
    SessionCreate,
    SessionResponse,
    SessionStepUpdate,
    ConsentSubmit,
    EligibilitySubmit,
    EligibilityResponse,
    ProlificIdSubmit,
    ComprehensionCheckSubmit,
    ComprehensionResult,
    TrialEventSubmit,
    TrialBatchSubmit,
    QuestionnaireSubmit,
    CompletionResponse,
    ConditionAssignmentResponse,
)
from app.services import (
    session_service,
    consent_service,
    eligibility_service,
    assignment_service,
    trial_service,
    questionnaire_service,
)
from app.studies import get_study_config
from app.models.participant import ProlificLink, StudySession, ConditionAssignment

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.post("", response_model=SessionResponse)
def create_session(data: SessionCreate, db: Session = Depends(get_db)):
    result = session_service.create_participant_and_session(
        db, data.study_key, data.prolific_id
    )
    return result


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(session_id: int, db: Session = Depends(get_db)):
    result = session_service.get_session(db, session_id)
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    return result


@router.patch("/{session_id}/step", response_model=SessionResponse)
def update_step(session_id: int, data: SessionStepUpdate, db: Session = Depends(get_db)):
    result = session_service.update_session_step(db, session_id, data.current_step)
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    return result


@router.post("/{session_id}/consent")
def submit_consent(session_id: int, data: ConsentSubmit, db: Session = Depends(get_db)):
    try:
        return consent_service.submit_consent(db, session_id, data.consent_version)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{session_id}/eligibility", response_model=EligibilityResponse)
def submit_eligibility(
    session_id: int, data: EligibilitySubmit, db: Session = Depends(get_db)
):
    try:
        return eligibility_service.submit_eligibility(
            db, session_id, data.age_18_or_older, data.english_fluent
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{session_id}/prolific-id")
def submit_prolific_id(
    session_id: int, data: ProlificIdSubmit, db: Session = Depends(get_db)
):
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    link = ProlificLink(
        participant_id=session.participant_id, prolific_id=data.prolific_id
    )
    db.add(link)
    db.commit()
    return {"status": "ok"}


@router.post("/{session_id}/assign-condition", response_model=ConditionAssignmentResponse)
def assign_condition(session_id: int, db: Session = Depends(get_db)):
    try:
        return assignment_service.assign_condition(db, session_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{session_id}/comprehension-check", response_model=ComprehensionResult)
def check_comprehension(
    session_id: int, data: ComprehensionCheckSubmit, db: Session = Depends(get_db)
):
    config = get_study_config(data.study_key)
    if not config:
        raise HTTPException(status_code=404, detail="Study not found")

    questions = config.comprehension_questions

    # Dynamically adjust correct answers based on condition assignment
    # (e.g., counterbalanced instructed option)
    assignment = (
        db.query(ConditionAssignment)
        .filter(ConditionAssignment.session_id == session_id)
        .first()
    )
    instructed_option = None
    if assignment and assignment.assignment_payload:
        instructed_option = assignment.assignment_payload.get("instructed_option")

    feedback = {}
    correct = 0
    for q in questions:
        key = q["question"]
        correct_answer = q["correct_answer"]

        # Swap "Option A"/"Option B" if instructed option was counterbalanced
        if instructed_option == "B" and correct_answer in ("Option A", "Option B"):
            correct_answer = "Option B" if correct_answer == "Option A" else "Option A"

        submitted = data.answers.get(key, "")
        is_correct = submitted == correct_answer
        feedback[key] = is_correct
        if is_correct:
            correct += 1

    return ComprehensionResult(
        passed=correct == len(questions),
        correct_count=correct,
        total_count=len(questions),
        feedback=feedback,
    )


@router.post("/{session_id}/trials")
def submit_trial(
    session_id: int, data: TrialEventSubmit, db: Session = Depends(get_db)
):
    return trial_service.log_trial_event(db, session_id, data)


@router.post("/{session_id}/trials/batch")
def submit_trial_batch(
    session_id: int, data: TrialBatchSubmit, db: Session = Depends(get_db)
):
    return trial_service.log_trial_batch(db, session_id, data.events)


@router.post("/{session_id}/questionnaire")
def submit_questionnaire(
    session_id: int, data: QuestionnaireSubmit, db: Session = Depends(get_db)
):
    return questionnaire_service.submit_questionnaire(
        db, session_id, data.study_key, data.instrument_key, data.response_payload
    )


@router.post("/{session_id}/complete", response_model=CompletionResponse)
def complete_session(session_id: int, db: Session = Depends(get_db)):
    result = session_service.finalize_session(db, session_id)
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    return result
