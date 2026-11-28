import pytest

from app import app


# Create a Flask test client
@pytest.fixture
def client():

    app.config["TESTING"] = True
    app.config["DEMO_MODE"] = True

    with app.test_client() as client:
        yield client


# 1. Test backend health
def test_health(client):

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json()["ok"] is True


# 2. Test application configuration
def test_config(client):

    response = client.get("/api/config")
    data = response.get_json()

    assert response.status_code == 200
    assert data["demo_mode"] is True
    assert data["emergency_number"] == "112"


# 3. Test English first aid
def test_english_first_aid(client):

    response = client.get("/api/first-aid?lang=en")
    data = response.get_json()

    assert response.status_code == 200
    assert data["ok"] is True
    assert data["language"] == "en"
    assert len(data["data"]["dos"]) > 0
    assert len(data["data"]["donts"]) > 0


# 4. Test Hindi first aid
def test_hindi_first_aid(client):

    response = client.get("/api/first-aid?lang=hi")
    data = response.get_json()

    assert response.status_code == 200
    assert data["ok"] is True
    assert data["language"] == "hi"
    assert len(data["data"]["dos"]) > 0


# 5. Test unsupported language
def test_invalid_language(client):

    response = client.get("/api/first-aid?lang=xyz")

    assert response.status_code == 400
    assert response.get_json()["ok"] is False


# 6. Test emergency report generation
def test_generate_report(client):

    response = client.post("/api/report", json={
        "patient_name": "Demo Patient",
        "age": 25,
        "bite_site": "Left ankle",
        "symptoms": ["Swelling", "Pain"],
        "location": {
            "latitude": 23.0,
            "longitude": 76.0
        }
    })

    data = response.get_json()

    assert response.status_code == 200
    assert data["ok"] is True
    assert data["report"]["patient_name"] == "Demo Patient"
    assert data["report"]["age"] == 25
    assert data["report"]["report_id"]
    assert data["report"]["location"]["latitude"] == 23.0


# 7. Test report with missing information
def test_empty_report(client):

    response = client.post("/api/report", json={})
    data = response.get_json()

    assert response.status_code == 200
    assert data["report"]["patient_name"] == "Unknown"
    assert data["report"]["bite_time"] == "Unknown"


# 8. Test invalid report input
def test_invalid_report(client):

    response = client.post(
        "/api/report",
        json=["invalid", "data"]
    )

    assert response.status_code == 400
    assert response.get_json()["ok"] is False


# 9. Test voice assistance page
def test_voice_page(client):

    response = client.get("/voice-test")

    assert response.status_code == 200


# 10. Test report sharing page
def test_report_page(client):

    response = client.get("/static/report_test.html")

    assert response.status_code == 200


# 11. Test voice JavaScript availability
def test_voice_script(client):

    response = client.get("/static/js/voice.js")

    assert response.status_code == 200


# 12. Test report sharing JavaScript availability
def test_report_script(client):

    response = client.get("/static/js/report_share.js")

    assert response.status_code == 200


# 13. Ensure mock predictions are not treated as real
def test_mock_identification(client):

    response = client.post("/api/report", json={
        "identification": {
            "mode": "mock",
            "possible_species": ["Demo species"]
        }
    })

    assert response.status_code == 200

    report = response.get_json()["report"]

    assert report["identification"]["possible_species"] == []
    assert report["identification"]["status"] == "Unconfirmed"
    assert report["hospital_antivenom_status"] == "Not verified"
