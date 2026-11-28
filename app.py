
import json
import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

from services.report import generate_report
from services.emergency import emergency_bp


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()


# ==========================================
# 2. INITIALIZE FLASK APPLICATION
# ==========================================

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent

app.config["DEMO_MODE"] = (
    os.getenv("DEMO_MODE", "true").lower() == "true"
)

app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024


# ==========================================
# 3. REGISTER EMERGENCY SOS BLUEPRINT
# ==========================================

app.register_blueprint(emergency_bp)


# ==========================================
# 4. HOME PAGE
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# 5. BACKEND HEALTH CHECK
# ==========================================

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "ok": True,
        "project": "SnakeResQ AI",
        "message": "Backend is running successfully",
        "version": "1.0.0"
    })


# ==========================================
# 6. APPLICATION CONFIGURATION
# ==========================================

@app.route("/api/config", methods=["GET"])
def config():
    return jsonify({
        "ok": True,
        "demo_mode": app.config["DEMO_MODE"],
        "emergency_number": "112",
        "supported_languages": ["en", "hi"]
    })


# ==========================================
# 7. BILINGUAL FIRST-AID API
# ==========================================

@app.route("/api/first-aid", methods=["GET"])
def first_aid():

    language = request.args.get("lang", "en")

    if language not in ["en", "hi"]:
        return jsonify({
            "ok": False,
            "error": "Unsupported language"
        }), 400

    file_path = BASE_DIR / "data" / "first_aid.json"

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return jsonify({
            "ok": True,
            "language": language,
            "data": data[language]
        })

    except (OSError, ValueError, KeyError):
        return jsonify({
            "ok": False,
            "error": "First-aid content unavailable"
        }), 500


# ==========================================
# 8. VOICE ASSISTANCE TEST PAGE
# ==========================================

@app.route("/voice-test")
def voice_test():
    return render_template("voice_test.html")


# ==========================================
# 9. EMERGENCY PATIENT REPORT API
# ==========================================

@app.route("/api/report", methods=["POST"])
def create_report():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "ok": False,
            "error": "Invalid or missing JSON data"
        }), 400

    try:
        report = generate_report(data)

        return jsonify({
            "ok": True,
            "report": report
        }), 200

    except ValueError as error:
        return jsonify({
            "ok": False,
            "error": str(error)
        }), 400


# ==========================================
# 10. OVERSIZED UPLOAD ERROR HANDLER
# ==========================================

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "ok": False,
        "error": "Uploaded file is too large"
    }), 413


# ==========================================
# 11. START FLASK SERVER
# ==========================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
