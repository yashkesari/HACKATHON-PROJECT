import json
import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv
from services.report import generate_report


# Load environment variables
load_dotenv()

# Initialize Flask application
app = Flask(__name__)

# Application configuration
app.config["DEMO_MODE"] = (
    os.getenv("DEMO_MODE", "true").lower() == "true"
)

app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024

# Project base directory
BASE_DIR = Path(__file__).resolve().parent


# ==========================================
# 1. HOME PAGE
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# 2. BACKEND HEALTH CHECK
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
# 3. APPLICATION CONFIGURATION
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
# 4. BILINGUAL FIRST-AID API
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
# 5. VOICE ASSISTANCE TEST PAGE
# ==========================================

@app.route("/voice-test")
def voice_test():
    return render_template("voice_test.html")


# ==========================================
# 6. EMERGENCY PATIENT REPORT API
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
# 7. OVERSIZED UPLOAD ERROR HANDLER
# ==========================================

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "ok": False,
        "error": "Uploaded file is too large"
    }), 413


# ==========================================
# START FLASK SERVER
# KEEP THIS BLOCK AT THE BOTTOM
# ==========================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
