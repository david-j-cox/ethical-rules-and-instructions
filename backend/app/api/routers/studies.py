from fastapi import APIRouter, HTTPException
from app.studies import get_study_config, list_studies

router = APIRouter(prefix="/api/studies", tags=["studies"])


@router.get("")
def get_studies():
    return list_studies()


@router.get("/{study_key}/config")
def get_config(study_key: str):
    config = get_study_config(study_key)
    if not config:
        raise HTTPException(status_code=404, detail="Study not found")
    return {
        "study_key": config.study_key,
        "title": config.title,
        "version": config.version,
        "description": config.description,
        "consent_text": config.consent_text,
        "consent_version": config.consent_version,
        "eligibility_criteria": config.eligibility_criteria,
        "instructions": config.instructions,
        "comprehension_questions": config.comprehension_questions,
        "practice_config": config.practice_config,
        "blocks_config": config.blocks_config,
        "condition_assignment_rules": config.condition_assignment_rules,
        "questionnaires": config.questionnaires,
        "completion_message": config.completion_message,
        "metadata": config.metadata,
    }
