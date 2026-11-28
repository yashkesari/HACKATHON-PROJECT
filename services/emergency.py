"""SOS/location blueprint. No dispatch, persistence, or external API calls."""
from urllib.parse import quote
from flask import Blueprint, jsonify, request, current_app

emergency_bp = Blueprint('emergency', __name__)
EMERGENCY_NUMBER = '112'  # India ERSS; user must initiate the call.


def _valid_coordinate(value, low, high):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not (low <= number <= high):
        return None
    return number


@emergency_bp.post('/api/emergency/location')
def create_emergency_location():
    """Validate GPS coordinates and return a Google Maps hospital-search URL."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(ok=False, error='Send a JSON object containing latitude and longitude.'), 400
    lat = _valid_coordinate(payload.get('latitude'), -90, 90)
    lng = _valid_coordinate(payload.get('longitude'), -180, 180)
    if lat is None or lng is None:
        return jsonify(ok=False, error='Valid latitude and longitude are required.'), 400
    accuracy = payload.get('accuracy_m')
    if accuracy is not None:
        try:
            accuracy = float(accuracy)
            if accuracy < 0 or accuracy > 100000:
                raise ValueError
        except (TypeError, ValueError):
            return jsonify(ok=False, error='accuracy_m must be between 0 and 100000.'), 400
    maps_url = (
        'https://www.google.com/maps/search/?api=1&query=' +
        quote(f'hospitals near {lat:.6f},{lng:.6f}', safe=',')
    )
    return jsonify(
        ok=True,
        emergency_number=EMERGENCY_NUMBER,
        latitude=lat,
        longitude=lng,
        accuracy_m=accuracy,
        maps_url=maps_url,
        call_uri=f'tel:{EMERGENCY_NUMBER}',
        demo_mode=bool(current_app.config.get('SOS_DEMO_MODE', True)),
        dispatch_status='not_dispatched',
        notice='This prototype does not contact an ambulance or hospital. Call the emergency number yourself. GPS accuracy may vary.'
    ), 200
