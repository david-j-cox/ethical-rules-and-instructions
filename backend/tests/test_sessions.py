def test_create_session(client):
    response = client.post("/api/sessions", json={"study_key": "demo_study"})
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert "participant_code" in data
    assert data["study_key"] == "demo_study"
    assert data["session_status"] == "started"
    assert data["current_step"] == "welcome"


def test_get_session(client, test_session):
    session_id = test_session["session_id"]
    response = client.get(f"/api/sessions/{session_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == session_id
    assert data["participant_code"] == test_session["participant_code"]


def test_get_session_not_found(client):
    response = client.get("/api/sessions/99999")
    assert response.status_code == 404


def test_update_step(client, test_session):
    session_id = test_session["session_id"]
    response = client.patch(
        f"/api/sessions/{session_id}/step",
        json={"current_step": "consent"},
    )
    assert response.status_code == 200
    assert response.json()["current_step"] == "consent"


def test_session_resumability(client, test_session):
    session_id = test_session["session_id"]
    client.patch(
        f"/api/sessions/{session_id}/step",
        json={"current_step": "instructions"},
    )
    response = client.get(f"/api/sessions/{session_id}")
    assert response.json()["current_step"] == "instructions"


def test_duplicate_completion(client, test_session):
    session_id = test_session["session_id"]
    r1 = client.post(f"/api/sessions/{session_id}/complete")
    assert r1.status_code == 200
    code1 = r1.json()["completion_code"]

    r2 = client.post(f"/api/sessions/{session_id}/complete")
    assert r2.status_code == 200
    assert r2.json()["completion_code"] == code1
