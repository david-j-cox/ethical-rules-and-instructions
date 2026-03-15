def test_eligible_participant(client, test_session):
    session_id = test_session["session_id"]
    response = client.post(
        f"/api/sessions/{session_id}/eligibility",
        json={"age_18_or_older": True, "english_fluent": True},
    )
    assert response.status_code == 200
    assert response.json()["eligible"] is True


def test_ineligible_underage(client, test_session):
    session_id = test_session["session_id"]
    response = client.post(
        f"/api/sessions/{session_id}/eligibility",
        json={"age_18_or_older": False, "english_fluent": True},
    )
    assert response.status_code == 200
    assert response.json()["eligible"] is False


def test_ineligible_not_fluent(client, test_session):
    session_id = test_session["session_id"]
    response = client.post(
        f"/api/sessions/{session_id}/eligibility",
        json={"age_18_or_older": True, "english_fluent": False},
    )
    assert response.status_code == 200
    assert response.json()["eligible"] is False
