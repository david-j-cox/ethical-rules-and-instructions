def test_complete_session(client, test_session):
    session_id = test_session["session_id"]
    response = client.post(f"/api/sessions/{session_id}/complete")
    assert response.status_code == 200
    data = response.json()
    assert "completion_code" in data
    assert "completed_at" in data


def test_completion_code_format(client, test_session):
    session_id = test_session["session_id"]
    response = client.post(f"/api/sessions/{session_id}/complete")
    code = response.json()["completion_code"]
    assert isinstance(code, str)
    assert len(code) > 0
    assert "-" in code


def test_session_status_after_completion(client, test_session):
    session_id = test_session["session_id"]
    client.post(f"/api/sessions/{session_id}/complete")
    response = client.get(f"/api/sessions/{session_id}")
    assert response.json()["session_status"] == "completed"
