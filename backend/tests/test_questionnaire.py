def test_submit_questionnaire(client, test_session):
    session_id = test_session["session_id"]
    response = client.post(
        f"/api/sessions/{session_id}/questionnaire",
        json={
            "study_key": "demo_study",
            "instrument_key": "post_task",
            "response_payload": {
                "difficulty": 4,
                "engagement": 5,
                "effort": 6,
                "fatigue": 3,
                "strategy": "I tried my best",
            },
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["instrument_key"] == "post_task"
    assert "completed_at" in data


def test_questionnaire_data_in_export(client, test_session):
    session_id = test_session["session_id"]
    client.post(
        f"/api/sessions/{session_id}/questionnaire",
        json={
            "study_key": "demo_study",
            "instrument_key": "post_task",
            "response_payload": {"difficulty": 5},
        },
    )
    export = client.get("/api/admin/export/demo_study/questionnaires")
    assert export.status_code == 200
    assert "post_task" in export.text
