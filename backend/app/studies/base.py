from dataclasses import dataclass, field
from typing import Any


@dataclass
class StudyConfig:
    study_key: str
    title: str
    version: str
    description: str
    consent_text: str
    consent_version: str
    eligibility_criteria: dict[str, Any]
    instructions: str
    comprehension_questions: list[dict[str, Any]]
    practice_config: dict[str, Any] | None = None
    blocks_config: list[dict[str, Any]] = field(default_factory=list)
    condition_assignment_rules: dict[str, Any] = field(default_factory=dict)
    questionnaires: list[dict[str, Any]] = field(default_factory=list)
    completion_message: str = "Thank you for participating!"
    metadata: dict[str, Any] = field(default_factory=dict)
