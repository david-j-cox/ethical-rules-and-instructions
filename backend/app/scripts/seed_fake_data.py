"""Seed the database with fake participant data for testing."""

import argparse
import datetime
import json
import random
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.participant import (
    Participant,
    ProlificLink,
    ConsentRecord,
    EligibilityRecord,
    StudySession,
    ConditionAssignment,
    TrialEvent,
    QuestionnaireResponse,
    CompletionRecord,
)
from app.core.security import generate_participant_code, generate_completion_code


def seed(database_url: str, study_key: str = "demo_study", n: int = 10):
    engine = create_engine(database_url)
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    conditions = ["speed_emphasis", "accuracy_emphasis"]
    stimuli = ["Cat", "Table", "Bird", "Lamp", "Fish", "Phone", "Horse", "Book"]

    for i in range(n):
        participant = Participant(public_participant_code=generate_participant_code())
        db.add(participant)
        db.flush()

        # Prolific link (stored separately)
        link = ProlificLink(
            participant_id=participant.id,
            prolific_id=f"FAKE_PROLIFIC_{i:04d}",
        )
        db.add(link)

        # Consent
        db.add(ConsentRecord(
            participant_id=participant.id,
            consent_version="1.0.0",
        ))

        # Eligibility
        db.add(EligibilityRecord(
            participant_id=participant.id,
            age_18_or_older=True,
            english_fluent=True,
            eligible=True,
        ))

        # Session
        is_complete = random.random() > 0.2
        session = StudySession(
            participant_id=participant.id,
            study_key=study_key,
            session_status="completed" if is_complete else "started",
            current_step="complete" if is_complete else random.choice(["task", "questionnaire"]),
            study_version="1.0.0",
            ended_at=datetime.datetime.utcnow() if is_complete else None,
        )
        db.add(session)
        db.flush()

        # Condition assignment
        condition = random.choice(conditions)
        db.add(ConditionAssignment(
            session_id=session.id,
            study_key=study_key,
            assignment_payload={"condition": condition, "mode": "between_subject"},
            randomization_seed=f"seed_{i}",
        ))

        # Trial events
        for block in range(2):
            for trial, stim in enumerate(stimuli):
                rt = random.randint(200, 1500)
                correct = random.random() > 0.15
                db.add(TrialEvent(
                    session_id=session.id,
                    study_key=study_key,
                    block_number=block,
                    trial_number=trial,
                    event_type="response",
                    event_payload={
                        "stimulus": stim,
                        "response": "living" if correct else "nonliving",
                        "correct": correct,
                        "rt_ms": rt,
                    },
                ))

        # Questionnaire
        db.add(QuestionnaireResponse(
            session_id=session.id,
            study_key=study_key,
            instrument_key="post_task",
            response_payload={
                "difficulty": random.randint(1, 7),
                "engagement": random.randint(1, 7),
                "effort": random.randint(1, 7),
                "fatigue": random.randint(1, 7),
                "strategy": "I tried to respond quickly",
            },
        ))

        # Completion
        if is_complete:
            db.add(CompletionRecord(
                session_id=session.id,
                completion_code=generate_completion_code(study_key),
            ))

    db.commit()
    db.close()
    print(f"Seeded {n} fake participants for study '{study_key}'.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed fake data")
    parser.add_argument(
        "--database-url",
        default=os.environ.get(
            "DATABASE_URL",
            "postgresql://postgres:postgres@localhost:5432/experiment_platform",
        ),
    )
    parser.add_argument("--study-key", default="demo_study")
    parser.add_argument("--count", type=int, default=10)
    args = parser.parse_args()
    seed(args.database_url, args.study_key, args.count)
