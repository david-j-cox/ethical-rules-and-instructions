from app.studies.demo_study import DEMO_STUDY_CONFIG

STUDY_REGISTRY: dict[str, "StudyConfig"] = {
    "demo_study": DEMO_STUDY_CONFIG,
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
