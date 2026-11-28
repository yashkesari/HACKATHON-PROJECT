"""Text translation endpoint. Preserves source text and labels machine translation."""
import os
from flask import Blueprint, request, jsonify, current_app
from .member2_ai import translate_with_ai, ProviderError

translator_bp = Blueprint('translator', __name__)

@translator_bp.post('/api/translate')
def translate():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(ok=False, error='Send a JSON object.'), 400
    text = data.get('text')
    source = data.get('source_language')
    target = data.get('target_language')
    if not all(isinstance(x, str) and x.strip() for x in (text, source, target)):
        return jsonify(ok=False, error='text, source_language and target_language are required.'), 400
    if len(text) > 3000 or len(source) > 40 or len(target) > 40:
        return jsonify(ok=False, error='Input exceeds allowed length.'), 400
    mode = current_app.config.get('AI_MODE', os.getenv('AI_MODE', 'mock')).lower()
    try:
        translated = translate_with_ai(text.strip(), source.strip(), target.strip(), mode)
    except ProviderError as exc:
        return jsonify(ok=False, error=str(exc)), 503
    return jsonify(ok=True, mode=mode, original_text=text.strip(), translated_text=translated,
        notice='Machine translation may contain errors. Confirm critical medical details with a qualified interpreter or clinician.')
