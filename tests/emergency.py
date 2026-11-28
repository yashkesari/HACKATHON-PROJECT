import pytest
from app import create_app

@pytest.fixture
def client():
    app = create_app({'TESTING': True, 'SOS_DEMO_MODE': True})
    return app.test_client()

def test_home_page_loads(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'SOS' in response.data

def test_valid_coordinates_return_maps_url(client):
    response = client.post('/api/emergency/location', json={
        'latitude': 23.0195, 'longitude': 76.7221, 'accuracy_m': 18
    })
    data = response.get_json()
    assert response.status_code == 200
    assert data['ok'] is True
    assert 'google.com/maps/search/' in data['maps_url']
    assert data['call_uri'] == 'tel:112'
    assert data['dispatch_status'] == 'not_dispatched'
    assert data['demo_mode'] is True

def test_missing_json_rejected(client):
    assert client.post('/api/emergency/location', data='not json').status_code == 400

def test_missing_coordinate_rejected(client):
    response = client.post('/api/emergency/location', json={'latitude': 20})
    assert response.status_code == 400

def test_out_of_range_coordinate_rejected(client):
    response = client.post('/api/emergency/location', json={'latitude': 91, 'longitude': 70})
    assert response.status_code == 400

def test_non_numeric_coordinate_rejected(client):
    response = client.post('/api/emergency/location', json={'latitude': 'north', 'longitude': 70})
    assert response.status_code == 400

def test_invalid_accuracy_rejected(client):
    response = client.post('/api/emergency/location', json={'latitude': 20, 'longitude': 70, 'accuracy_m': -1})
    assert response.status_code == 400

def test_live_mode_flag(client):

    app = create_app({
        "TESTING": True,
        "DEMO_MODE": False,
        "SOS_DEMO_MODE": False
    })

    response = app.test_client().post(
        "/api/emergency/location",
        json={
            "latitude": 20,
            "longitude": 70
        }
    )

    assert response.status_code == 200
    assert response.get_json()["demo_mode"] is False
    assert response.get_json()["dispatch_status"] == "not_dispatched"


def test_global_demo_mode_override(client):

    app = create_app({
        "TESTING": True,
        "DEMO_MODE": True,
        "SOS_DEMO_MODE": False
    })

    response = app.test_client().post(
        "/api/emergency/location",
        json={
            "latitude": 20,
            "longitude": 70
        }
    )

    assert response.status_code == 200
    assert response.get_json()["demo_mode"] is True
