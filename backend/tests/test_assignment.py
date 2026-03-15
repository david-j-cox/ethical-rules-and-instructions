def test_condition_assignment(client, test_session):
    session_id = test_session["session_id"]
    response = client.post(f"/api/sessions/{session_id}/assign-condition")
    assert response.status_code == 200
    data = response.json()
    assert "assignment_payload" in data
    assert data["assignment_payload"]["mode"] == "between_subject"
    assert data["assignment_payload"]["condition"] in [
        "speed_emphasis",
        "accuracy_emphasis",
    ]


def test_assignment_reproducibility(client, test_session):
    session_id = test_session["session_id"]
    r1 = client.post(f"/api/sessions/{session_id}/assign-condition")
    r2 = client.post(f"/api/sessions/{session_id}/assign-condition")
    assert r1.json()["assignment_payload"] == r2.json()["assignment_payload"]
    assert r1.json()["randomization_seed"] == r2.json()["randomization_seed"]


def test_assignment_logged(client, test_session):
    session_id = test_session["session_id"]
    client.post(f"/api/sessions/{session_id}/assign-condition")
    response = client.get("/api/admin/export/demo_study/assignments")
    assert response.status_code == 200
