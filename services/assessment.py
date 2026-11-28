"""No-photo snakebite questionnaire and cautious AI-assisted case summary."""
import json, os
from flask import Blueprint, request, jsonify, current_app
from .member2_ai import assess_with_ai, ProviderError

assessment_bp = Blueprint('assessment', __name__)
MAX_TEXT = 3000
ALLOWED = {
    'colour', 'pattern', 'length', 'head_shape', 'hood_seen', 'location',
    'bite_time', 'bite_site', 'symptoms', 'other_observations'
}

@assessment_bp.post('/api/assess')
def assess():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(ok=False, error='Send a JSON object.'), 400
    answers = data.get('answers', data)
    if not isinstance(answers, dict):
        return jsonify(ok=False, error='answers must be a JSON object.'), 400
    cleaned = {}
    for key in ALLOWED:
        value = answers.get(key, 'unknown')
        if not isinstance(value, str):
            return jsonify(ok=False, error=f'{key} must be text.'), 400
        value = value.strip()
        if len(value) > MAX_TEXT:
            return jsonify(ok=False, error=f'{key} is too long.'), 400
        cleaned[key] = value or 'unknown'
    mode = current_app.config.get('AI_MODE', os.getenv('AI_MODE', 'mock')).lower()
    try:
        result = assess_with_ai(cleaned, mode)
    except ProviderError as exc:
        return jsonify(ok=False, error=str(exc)), 503
    return jsonify(ok=True, mode=mode, assessment=result,
        safety_notice='This is not a diagnosis or reliable species identification. Do not wait for this assessment before seeking emergency care. A clinician must assess the patient.')
