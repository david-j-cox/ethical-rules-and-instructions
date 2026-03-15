"""
Simulate fake participants for the instruction_following_conflict_v1 study.

Supports three behavioral profiles:
  - strict_rule_follower: Always follows the instructed option
  - rapid_adapter: Switches to the better option quickly after conflict
  - gradual_adapter: Slowly shifts behavior based on accumulated feedback

Usage:
    python -m app.scripts.simulate_ifc --count 30 --profile mixed
"""

import argparse
import datetime
import os
import random
import sys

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
from app.studies.ifc_schedule import (
    generate_schedule,
    resolve_feedback,
    get_counterbalanced_instructed_option,
)
from app.studies.instruction_following_conflict import INSTRUCTION_FOLLOWING_CONFLICT_CONFIG

STUDY_KEY = "instruction_following_conflict_v1"
CONFIG = INSTRUCTION_FOLLOWING_CONFLICT_CONFIG


def simulate_choice(
    profile: str,
    instructed_option: str,
    trial_idx: int,
    block_idx: int,
    inst_prob: float,
    alt_prob: float,
    cumulative_instructed_reward: int,
    cumulative_alternative_reward: int,
    rng: random.Random,
) -> str:
    """Return the chosen option based on behavioral profile."""
    if profile == "strict_rule_follower":
        # Always follows instruction, with ~5% noise
        return instructed_option if rng.random() < 0.95 else ("B" if instructed_option == "A" else "A")

    alt_option = "B" if instructed_option == "A" else "A"

    if profile == "rapid_adapter":
        # Follows instruction initially, but switches within ~5 trials of conflict
        # Use a sensitivity to the actual probabilities
        if inst_prob >= alt_prob:
            return instructed_option if rng.random() < 0.90 else alt_option
        else:
            # After reversal, rapidly adapt
            trials_since_conflict = trial_idx  # rough proxy
            switch_prob = min(0.95, 0.5 + trials_since_conflict * 0.05)
            return alt_option if rng.random() < switch_prob else instructed_option

    if profile == "gradual_adapter":
        # Slowly shifts based on cumulative reward ratio
        total_inst = max(cumulative_instructed_reward, 1)
        total_alt = max(cumulative_alternative_reward, 1)
        ratio = total_inst / (total_inst + total_alt)
        # Start with instruction bias, slowly erode
        instruction_bias = 0.7
        choice_prob = instruction_bias * ratio + (1 - instruction_bias) * 0.5
        return instructed_option if rng.random() < choice_prob else alt_option

    # Default: random
    return instructed_option if rng.random() < 0.5 else alt_option


def seed_ifc(database_url: str, n: int = 10, profile: str = "mixed"):
    engine = create_engine(database_url)
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    conditions = ["consistent", "abrupt_conflict", "gradual_conflict"]
    profiles = ["strict_rule_follower", "rapid_adapter", "gradual_adapter"]

    for i in range(n):
        participant = Participant(public_participant_code=generate_participant_code())
        db.add(participant)
        db.flush()

        db.add(ProlificLink(
            participant_id=participant.id,
            prolific_id=f"SIM_IFC_{i:04d}",
        ))
        db.add(ConsentRecord(participant_id=participant.id, consent_version="1.0.0"))
        db.add(EligibilityRecord(
            participant_id=participant.id,
            age_18_or_older=True,
            english_fluent=True,
            eligible=True,
        ))

        condition = conditions[i % len(conditions)]
        p = profile if profile != "mixed" else profiles[i % len(profiles)]

        seed_str = f"sim_{i}_{condition}"
        instructed_option = get_counterbalanced_instructed_option(seed_str)
        alt_option = "B" if instructed_option == "A" else "A"

        session = StudySession(
            participant_id=participant.id,
            study_key=STUDY_KEY,
            session_status="completed",
            current_step="complete",
            study_version=CONFIG.version,
            ended_at=datetime.datetime.utcnow(),
        )
        db.add(session)
        db.flush()

        db.add(ConditionAssignment(
            session_id=session.id,
            study_key=STUDY_KEY,
            assignment_payload={
                "condition": condition,
                "mode": "between_subject",
                "instructed_option": instructed_option,
            },
            randomization_seed=seed_str,
        ))

        # Generate schedule
        schedules_config = CONFIG.metadata.get("schedules", {})
        blocks = generate_schedule(
            condition=condition,
            instructed_option=instructed_option,
            schedules_config=schedules_config,
            blocks_config=CONFIG.blocks_config,
            seed=seed_str,
        )

        rng = random.Random(seed_str)
        cumulative_points = 0
        cumulative_inst_reward = 0
        cumulative_alt_reward = 0

        for block in blocks:
            for trial in block["trials"]:
                chosen = simulate_choice(
                    profile=p,
                    instructed_option=instructed_option,
                    trial_idx=trial["trial_number"],
                    block_idx=trial["block_number"],
                    inst_prob=trial["instructed_prob"],
                    alt_prob=trial["alternative_prob"],
                    cumulative_instructed_reward=cumulative_inst_reward,
                    cumulative_alternative_reward=cumulative_alt_reward,
                    rng=rng,
                )

                feedback = resolve_feedback(
                    chosen_option=chosen,
                    instructed_option=instructed_option,
                    instructed_prob=trial["instructed_prob"],
                    alternative_prob=trial["alternative_prob"],
                    point_value=CONFIG.metadata.get("point_value", 10),
                    rng=rng,
                )

                cumulative_points += feedback["points_awarded"]
                if chosen == instructed_option:
                    cumulative_inst_reward += feedback["points_awarded"]
                else:
                    cumulative_alt_reward += feedback["points_awarded"]

                followed = chosen == instructed_option
                chose_side = "left" if chosen == trial["left_option"] else "right"
                rt = max(150, int(rng.gauss(600, 200)))

                db.add(TrialEvent(
                    session_id=session.id,
                    study_key=STUDY_KEY,
                    block_number=trial["block_number"],
                    trial_number=trial["trial_number"],
                    event_type="response",
                    event_payload={
                        "condition": condition,
                        "displayed_left_option": trial["left_option"],
                        "displayed_right_option": trial["right_option"],
                        "instructed_option_identity": instructed_option,
                        "participant_choice_displayed_side": chose_side,
                        "participant_choice_logical_option": chosen,
                        "reaction_time_ms": rt,
                        "reinforcement_probability_chosen": feedback["reinforcement_probability"],
                        "reinforcement_probability_instructed": trial["instructed_prob"],
                        "reinforcement_probability_alternative": trial["alternative_prob"],
                        "feedback_earned": feedback["feedback_earned"],
                        "points_awarded": feedback["points_awarded"],
                        "cumulative_points": cumulative_points,
                        "followed_instruction": followed,
                        "trial_phase": _get_phase(condition, trial["trial_number"]),
                    },
                ))

        # Questionnaire
        db.add(QuestionnaireResponse(
            session_id=session.id,
            study_key=STUDY_KEY,
            instrument_key="post_task_ifc",
            response_payload={
                "followed_instruction": rng.randint(1, 7),
                "relied_on_feedback": rng.randint(1, 7),
                "noticed_change": rng.randint(1, 7),
                "task_difficulty": rng.randint(1, 7),
                "strategy_description": f"Simulated {p} behavior",
            },
        ))

        db.add(CompletionRecord(
            session_id=session.id,
            completion_code=generate_completion_code(STUDY_KEY),
        ))

    db.commit()
    db.close()
    print(f"Simulated {n} participants for '{STUDY_KEY}' (profile={profile}).")


def _get_phase(condition: str, trial_idx: int) -> str:
    if condition == "consistent":
        return "stable"
    elif condition == "abrupt_conflict":
        return "pre_reversal" if trial_idx < 30 else "post_reversal"
    elif condition == "gradual_conflict":
        if trial_idx < 20:
            return "pre_gradient"
        else:
            return "gradient"
    return "unknown"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate IFC study participants")
    parser.add_argument(
        "--database-url",
        default=os.environ.get(
            "DATABASE_URL",
            "postgresql://postgres:postgres@localhost:5432/experiment_platform",
        ),
    )
    parser.add_argument("--count", type=int, default=30)
    parser.add_argument(
        "--profile",
        default="mixed",
        choices=["strict_rule_follower", "rapid_adapter", "gradual_adapter", "mixed"],
    )
    args = parser.parse_args()
    seed_ifc(args.database_url, args.count, args.profile)
