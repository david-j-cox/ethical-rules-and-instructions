def test_prolific_id_separation(client):
    """Prolific ID must not appear in trial data exports."""
    r = client.post(
        "/api/sessions",
        json={"study_key": "demo_study", "prolific_id": "PROLIFIC_ABC123"},
    )
    session_id = r.json()["session_id"]

    client.post(
        f"/api/sessions/{session_id}/trials",
        json={
            "study_key": "demo_study",
            "block_number": 0,
            "trial_number": 0,
            "event_type": "response",
            "event_payload": {"stimulus": "Cat", "response": "living"},
        },
    )

    export = client.get("/api/admin/export/demo_study/trials")
    assert "PROLIFIC_ABC123" not in export.text


def test_prolific_id_stored(client):
    """Prolific ID should be stored when submitted."""
    r = client.post("/api/sessions", json={"study_key": "demo_study"})
    session_id = r.json()["session_id"]

    response = client.post(
        f"/api/sessions/{session_id}/prolific-id",
        json={"prolific_id": "PROLIFIC_XYZ789"},
    )
    assert response.status_code == 200


def test_behavioral_data_deidentified(client):
    """Exported behavioral data should not contain personal identifiers."""
    r = client.post(
        "/api/sessions",
        json={"study_key": "demo_study", "prolific_id": "PROLIFIC_SECRET"},
    )
    session_id = r.json()["session_id"]

    client.post(
        f"/api/sessions/{session_id}/trials",
        json={
            "study_key": "demo_study",
            "block_number": 0,
            "trial_number": 0,
            "event_type": "response",
            "event_payload": {"stimulus": "Test"},
        },
    )
    client.post(
        f"/api/sessions/{session_id}/questionnaire",
        json={
            "study_key": "demo_study",
            "instrument_key": "post_task",
            "response_payload": {"difficulty": 3},
        },
    )

    for endpoint in ["trials", "questionnaires", "sessions"]:
        export = client.get(f"/api/admin/export/demo_study/{endpoint}")
        assert "PROLIFIC_SECRET" not in export.text

    sessions_export = client.get("/api/admin/export/demo_study/sessions")
    assert "participant_code" in sessions_export.text
