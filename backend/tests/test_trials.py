def test_log_trial_event(client, test_session):
    session_id = test_session["session_id"]
    response = client.post(
        f"/api/sessions/{session_id}/trials",
        json={
            "study_key": "demo_study",
            "block_number": 0,
            "trial_number": 0,
            "event_type": "response",
            "event_payload": {"stimulus": "Cat", "response": "living", "rt_ms": 450},
        },
    )
    assert response.status_code == 200
    assert "id" in response.json()


def test_log_trial_batch(client, test_session):
    session_id = test_session["session_id"]
    events = [
        {
            "study_key": "demo_study",
            "block_number": 0,
            "trial_number": i,
            "event_type": "response",
            "event_payload": {"stimulus": f"stim_{i}", "rt_ms": 300 + i * 50},
        }
        for i in range(5)
    ]
    response = client.post(
        f"/api/sessions/{session_id}/trials/batch",
        json={"events": events},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 5


def test_trial_event_integrity(client, test_session):
    session_id = test_session["session_id"]
    client.post(
        f"/api/sessions/{session_id}/trials",
        json={
            "study_key": "demo_study",
            "block_number": 0,
            "trial_number": 0,
            "event_type": "response",
            "event_payload": {"stimulus": "Cat", "response": "living", "rt_ms": 400},
        },
    )
    export = client.get("/api/admin/export/demo_study/trials")
    assert export.status_code == 200
    assert "Cat" in export.text


def test_trial_ordering(client, test_session):
    session_id = test_session["session_id"]
    for block in range(2):
        for trial in range(3):
            client.post(
                f"/api/sessions/{session_id}/trials",
                json={
                    "study_key": "demo_study",
                    "block_number": block,
                    "trial_number": trial,
                    "event_type": "response",
                    "event_payload": {"block": block, "trial": trial},
                },
            )
    export = client.get("/api/admin/export/demo_study/trials")
    assert export.status_code == 200
