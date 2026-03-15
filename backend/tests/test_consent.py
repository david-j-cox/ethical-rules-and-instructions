def test_submit_consent(client, test_session):
    session_id = test_session["session_id"]
    response = client.post(
        f"/api/sessions/{session_id}/consent",
        json={"consent_version": "1.0.0"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["consent_version"] == "1.0.0"
    assert "consented_at" in data


def test_consent_invalid_session(client):
    response = client.post(
        "/api/sessions/99999/consent",
        json={"consent_version": "1.0.0"},
    )
    assert response.status_code == 404
