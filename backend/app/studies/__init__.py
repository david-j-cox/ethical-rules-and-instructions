from app.studies.demo_study import DEMO_STUDY_CONFIG
from app.studies.instruction_following_conflict import INSTRUCTION_FOLLOWING_CONFLICT_CONFIG

STUDY_REGISTRY: dict[str, "StudyConfig"] = {
    "demo_study": DEMO_STUDY_CONFIG,
    "instruction_following_conflict_v1": INSTRUCTION_FOLLOWING_CONFLICT_CONFIG,
}


def get_study_config(study_key: str):
    return STUDY_REGISTRY.get(study_key)


def list_studies() -> list[dict]:
    return [
        {
            "study_key": cfg.study_key,
            "title": cfg.title,
            "version": cfg.version,
            "description": cfg.description,
        }
        for cfg in STUDY_REGISTRY.values()
    ]
