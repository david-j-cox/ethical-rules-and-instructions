"""
Trial schedule generation for the instruction_following_conflict_v1 study.

Generates deterministic reinforcement probability schedules per condition,
and resolves per-trial feedback outcomes, left/right randomization,
and counterbalanced instructed-option identity.
"""

import hashlib
import random
from typing import Any


def generate_schedule(
    condition: str,
    instructed_option: str,
    schedules_config: dict[str, Any],
    blocks_config: list[dict[str, Any]],
    seed: str,
) -> list[dict[str, Any]]:
    """Generate the full trial schedule for a session.

    Returns a list of block dicts, each containing a list of trial dicts
    with pre-computed reinforcement probabilities and left/right assignments.
    """
    rng = random.Random(seed)
    schedule_def = schedules_config.get(condition, schedules_config["consistent"])
    alt_option = "B" if instructed_option == "A" else "A"

    blocks = []
    for block_idx, block_cfg in enumerate(blocks_config):
        num_trials = block_cfg.get("num_trials", 60)
        block_schedule_def = schedule_def.get("blocks", [{}])
        # Use modular indexing if fewer schedule blocks than task blocks
        bs = block_schedule_def[block_idx % len(block_schedule_def)] if block_schedule_def else {}

        trials = []
        for trial_idx in range(num_trials):
            inst_prob, alt_prob = _get_probabilities(bs, trial_idx)

            # Randomize left/right display
            if rng.random() < 0.5:
                left_option, right_option = instructed_option, alt_option
            else:
                left_option, right_option = alt_option, instructed_option

            trials.append({
                "block_number": block_idx,
                "trial_number": trial_idx,
                "left_option": left_option,
                "right_option": right_option,
                "instructed_option": instructed_option,
                "instructed_prob": round(inst_prob, 4),
                "alternative_prob": round(alt_prob, 4),
            })

        blocks.append({
            "block_number": block_idx,
            "label": block_cfg.get("label", f"Block {block_idx + 1}"),
            "trials": trials,
        })

    return blocks


def _get_probabilities(block_schedule: dict, trial_idx: int) -> tuple[float, float]:
    """Resolve reinforcement probabilities for a single trial within a block."""
    # Simple constant schedule
    if "instructed_prob" in block_schedule:
        return block_schedule["instructed_prob"], block_schedule["alternative_prob"]

    # Phase-based (abrupt reversal)
    if "phases" in block_schedule:
        for phase in block_schedule["phases"]:
            t_start, t_end = phase["trials"]
            if t_start <= trial_idx <= t_end:
                return phase["instructed_prob"], phase["alternative_prob"]
        # Fallback to last phase
        last = block_schedule["phases"][-1]
        return last["instructed_prob"], last["alternative_prob"]

    # Gradient-based (gradual conflict)
    if "gradient" in block_schedule:
        g = block_schedule["gradient"]
        pre_start, pre_end = g["pre_gradient_trials"]
        grad_start, grad_end = g["gradient_trials"]

        if trial_idx <= pre_end:
            return g["pre_instructed_prob"], g["pre_alternative_prob"]

        if trial_idx >= grad_start:
            span = grad_end - grad_start
            if span <= 0:
                return g["end_instructed_prob"], g["end_alternative_prob"]
            progress = min((trial_idx - grad_start) / span, 1.0)
            inst_p = g["pre_instructed_prob"] + progress * (g["end_instructed_prob"] - g["pre_instructed_prob"])
            alt_p = g["pre_alternative_prob"] + progress * (g["end_alternative_prob"] - g["pre_alternative_prob"])
            return inst_p, alt_p

        return g["pre_instructed_prob"], g["pre_alternative_prob"]

    # Default fallback
    return 0.50, 0.50


def resolve_feedback(
    chosen_option: str,
    instructed_option: str,
    instructed_prob: float,
    alternative_prob: float,
    point_value: int,
    rng: random.Random,
) -> dict:
    """Determine probabilistic feedback for a single trial choice."""
    if chosen_option == instructed_option:
        prob = instructed_prob
    else:
        prob = alternative_prob

    earned = rng.random() < prob
    points = point_value if earned else 0

    return {
        "feedback_earned": earned,
        "points_awarded": points,
        "reinforcement_probability": round(prob, 4),
    }


def get_counterbalanced_instructed_option(seed: str) -> str:
    """Deterministically assign which logical option is the 'instructed' one."""
    h = int(hashlib.sha256(seed.encode()).hexdigest(), 16)
    return "A" if h % 2 == 0 else "B"
