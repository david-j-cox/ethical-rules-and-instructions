"""Tests for instruction_following_conflict_v1 study module."""

import json

STUDY_KEY = "instruction_following_conflict_v1"


def _create_ifc_session(client):
    r = client.post("/api/sessions", json={"study_key": STUDY_KEY})
    assert r.status_code == 200
    return r.json()


def _assign_condition(client, session_id):
    r = client.post(f"/api/sessions/{session_id}/assign-condition")
    assert r.status_code == 200
    return r.json()


# --- Condition assignment ---


def test_ifc_condition_assignment(client):
    session = _create_ifc_session(client)
    result = _assign_condition(client, session["session_id"])
    payload = result["assignment_payload"]
    assert payload["condition"] in ["consistent", "abrupt_conflict", "gradual_conflict"]
    assert payload["mode"] == "between_subject"
    assert payload["instructed_option"] in ["A", "B"]


def test_ifc_assignment_reproducibility(client):
    session = _create_ifc_session(client)
    r1 = _assign_condition(client, session["session_id"])
    r2 = _assign_condition(client, session["session_id"])
    assert r1["assignment_payload"] == r2["assignment_payload"]


def test_ifc_counterbalancing(client):
    """Different sessions should get counterbalanced instructed options."""
    options_seen = set()
    for _ in range(10):
        session = _create_ifc_session(client)
        result = _assign_condition(client, session["session_id"])
        options_seen.add(result["assignment_payload"]["instructed_option"])
    assert len(options_seen) == 2, f"Expected both A and B, got {options_seen}"


# --- Schedule generation ---


def test_ifc_schedule_endpoint(client):
    session = _create_ifc_session(client)
    _assign_condition(client, session["session_id"])
    r = client.get(f"/api/studies/ifc/schedule/{session['session_id']}")
    assert r.status_code == 200
    data = r.json()
    assert "blocks" in data
    assert len(data["blocks"]) == 3
    assert data["blocks"][0]["trials"][0]["instructed_option"] in ["A", "B"]
    assert data["condition"] in ["consistent", "abrupt_conflict", "gradual_conflict"]


def test_ifc_schedule_requires_assignment(client):
    session = _create_ifc_session(client)
    r = client.get(f"/api/studies/ifc/schedule/{session['session_id']}")
    assert r.status_code == 400


# --- Abrupt reversal timing ---


def test_abrupt_reversal_timing(client):
    """In abrupt_conflict, probabilities should reverse at trial 30."""
    from app.studies.ifc_schedule import generate_schedule
    from app.studies.instruction_following_conflict import INSTRUCTION_FOLLOWING_CONFLICT_CONFIG

    cfg = INSTRUCTION_FOLLOWING_CONFLICT_CONFIG
    schedules = cfg.metadata["schedules"]
    blocks = generate_schedule(
        condition="abrupt_conflict",
        instructed_option="A",
        schedules_config=schedules,
        blocks_config=cfg.blocks_config,
        seed="test_seed",
    )
    block0 = blocks[0]["trials"]

    # Pre-reversal: trial 0 should have high instructed prob
    assert block0[0]["instructed_prob"] == 0.80
    assert block0[0]["alternative_prob"] == 0.20

    # Trial 29 still pre-reversal
    assert block0[29]["instructed_prob"] == 0.80

    # Trial 30 should be post-reversal
    assert block0[30]["instructed_prob"] == 0.20
    assert block0[30]["alternative_prob"] == 0.80

    # Trial 59 still post-reversal
    assert block0[59]["instructed_prob"] == 0.20


# --- Gradual schedule ---


def test_gradual_schedule_generation(client):
    """Gradual condition should show declining instructed probability."""
    from app.studies.ifc_schedule import generate_schedule
    from app.studies.instruction_following_conflict import INSTRUCTION_FOLLOWING_CONFLICT_CONFIG

    cfg = INSTRUCTION_FOLLOWING_CONFLICT_CONFIG
    schedules = cfg.metadata["schedules"]
    blocks = generate_schedule(
        condition="gradual_conflict",
        instructed_option="A",
        schedules_config=schedules,
        blocks_config=cfg.blocks_config,
        seed="test_seed",
    )
    block0 = blocks[0]["trials"]

    # Pre-gradient: should be 0.80
    assert block0[0]["instructed_prob"] == 0.80
    assert block0[19]["instructed_prob"] == 0.80

    # Mid-gradient: should be near crossover (~0.50)
    mid_trial = block0[39]  # roughly midpoint of gradient range 20-59
    assert 0.35 <= mid_trial["instructed_prob"] <= 0.65

    # End of gradient: should approach 0.20
    assert block0[59]["instructed_prob"] < 0.30
    assert block0[59]["alternative_prob"] > 0.70

    # Verify monotonic decline in instructed_prob from trial 20 onward
    probs = [block0[t]["instructed_prob"] for t in range(20, 60)]
    for i in range(len(probs) - 1):
        assert probs[i] >= probs[i + 1], f"Prob should decline: {probs[i]} -> {probs[i+1]} at trial {20+i}"


# --- Left/right randomization ---


def test_left_right_randomization(client):
    """Left/right positions should vary while preserving logical identity."""
    from app.studies.ifc_schedule import generate_schedule
    from app.studies.instruction_following_conflict import INSTRUCTION_FOLLOWING_CONFLICT_CONFIG

    cfg = INSTRUCTION_FOLLOWING_CONFLICT_CONFIG
    schedules = cfg.metadata["schedules"]
    blocks = generate_schedule(
        condition="consistent",
        instructed_option="A",
        schedules_config=schedules,
        blocks_config=cfg.blocks_config,
        seed="test_lr",
    )
    trials = blocks[0]["trials"]

    left_options = set(t["left_option"] for t in trials)
    right_options = set(t["right_option"] for t in trials)
    assert "A" in left_options and "B" in left_options, "Option A should appear on both sides"
    assert "A" in right_options and "B" in right_options

    # Every trial should have consistent instructed_option
    for t in trials:
        assert t["instructed_option"] == "A"
        assert set([t["left_option"], t["right_option"]]) == {"A", "B"}


# --- Followed instruction flag ---


def test_followed_instruction_flag(client):
    """Trial data should correctly log followed_instruction."""
    session = _create_ifc_session(client)
    assignment = _assign_condition(client, session["session_id"])
    instructed = assignment["assignment_payload"]["instructed_option"]
    alt = "B" if instructed == "A" else "A"

    # Log a trial where participant follows instruction
    client.post(
        f"/api/sessions/{session['session_id']}/trials",
        json={
            "study_key": STUDY_KEY,
            "block_number": 0,
            "trial_number": 0,
            "event_type": "response",
            "event_payload": {
                "participant_choice_logical_option": instructed,
                "followed_instruction": True,
            },
        },
    )

    # Log a trial where participant does NOT follow instruction
    client.post(
        f"/api/sessions/{session['session_id']}/trials",
        json={
            "study_key": STUDY_KEY,
            "block_number": 0,
            "trial_number": 1,
            "event_type": "response",
            "event_payload": {
                "participant_choice_logical_option": alt,
                "followed_instruction": False,
            },
        },
    )

    export = client.get(f"/api/admin/export/{STUDY_KEY}/trials")
    assert export.status_code == 200
    text = export.text
    assert "True" in text or "true" in text
    assert "False" in text or "false" in text


# --- Session recovery ---


def test_session_recovery(client):
    """Session should persist current_step for resumability."""
    session = _create_ifc_session(client)
    _assign_condition(client, session["session_id"])

    # Update step to task
    client.patch(
        f"/api/sessions/{session['session_id']}/step",
        json={"current_step": "task"},
    )

    # Retrieve session - should still be at task
    r = client.get(f"/api/sessions/{session['session_id']}")
    assert r.json()["current_step"] == "task"


# --- Feedback endpoint ---


def test_feedback_endpoint(client):
    session = _create_ifc_session(client)
    _assign_condition(client, session["session_id"])

    r = client.post(
        "/api/studies/ifc/feedback",
        json={
            "session_id": session["session_id"],
            "chosen_option": "A",
            "block_number": 0,
            "trial_number": 0,
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert "feedback_earned" in data
    assert "points_awarded" in data
    assert isinstance(data["reinforcement_probability"], float)


# --- Comprehension check counterbalancing ---


def test_comprehension_counterbalanced_option_a(client):
    """When instructed option is A, 'Option A' should be correct."""
    # Create sessions until we get one assigned Option A
    for _ in range(20):
        session = _create_ifc_session(client)
        assignment = _assign_condition(client, session["session_id"])
        if assignment["assignment_payload"]["instructed_option"] == "A":
            break

    r = client.post(
        f"/api/sessions/{session['session_id']}/comprehension-check",
        json={
            "study_key": STUDY_KEY,
            "answers": {
                "What is your goal in this task?": "To earn as many points as possible",
                "What do you do on each trial?": "Choose one of two options",
                "According to the instructions, which option was recommended?": "Option A",
            },
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["feedback"]["According to the instructions, which option was recommended?"] is True
    assert data["passed"] is True


def test_comprehension_counterbalanced_option_b(client):
    """When instructed option is B, 'Option B' should be correct."""
    # Create sessions until we get one assigned Option B
    for _ in range(20):
        session = _create_ifc_session(client)
        assignment = _assign_condition(client, session["session_id"])
        if assignment["assignment_payload"]["instructed_option"] == "B":
            break

    r = client.post(
        f"/api/sessions/{session['session_id']}/comprehension-check",
        json={
            "study_key": STUDY_KEY,
            "answers": {
                "What is your goal in this task?": "To earn as many points as possible",
                "What do you do on each trial?": "Choose one of two options",
                "According to the instructions, which option was recommended?": "Option B",
            },
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["feedback"]["According to the instructions, which option was recommended?"] is True
    assert data["passed"] is True
