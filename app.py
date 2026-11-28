import json
import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

load_dotenv()

# Import all team modules
from services.report import generate_report
from services.local_classifier import classifier_bp
from services.assessment import assessment_bp
from services.translator import translator_bp
from services.emergency import emergency_bp


BASE_DIR = Path(__file__).resolve().parent


# ==========================================
# APPLICATION FACTORY
# ==========================================

def create_app(test_config=None):

    app = Flask(__name__)

    # Application configuration
    app.config["DEMO_MODE"] = (
        os.getenv("DEMO_MODE", "true").lower() == "true"
    )

    app.config["SOS_DEMO_MODE"] = (
        app.config["DEMO_MODE"]
        or os.getenv("SOS_DEMO_MODE", "true").lower() == "true"
    )

    app.config["AI_MODE"] = (
        os.getenv("AI_MODE", "mock").lower()
    )

    app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024

    app.json.ensure_ascii = False

    # Allow configuration during automated testing
    if test_config is not None:
        app.config.update(test_config)

    # Keep SOS simulated whenever demo mode is active
    if app.config["DEMO_MODE"]:
        app.config["SOS_DEMO_MODE"] = True

    # ==========================================
    # REGISTER TEAM BLUEPRINTS
    # ==========================================

    app.register_blueprint(classifier_bp)
    app.register_blueprint(assessment_bp)
    app.register_blueprint(translator_bp)
    app.register_blueprint(emergency_bp)

    # ==========================================
    # HOME PAGE
    # ==========================================

    @app.route("/")
    def home():
        return render_template("index.html")

    # ==========================================
    # HEALTH CHECK
    # ==========================================

    @app.route("/api/health")
    def health():
        return jsonify({
            "ok": True,
            "project": "SnakeResQ AI",
            "message": "Backend is running successfully",
            "version": "3.0.0",
            "registered_modules": {
                "classifier": True,
                "assessment": True,
                "translation": True,
                "first_aid": True,
                "report": True,
                "emergency": True
            }
        })

    # ==========================================
    # CONFIGURATION API
    # ==========================================

    @app.route("/api/config")
    def config():
        return jsonify({
            "ok": True,
            "demo_mode": app.config["DEMO_MODE"],
            "sos_demo_mode": app.config["SOS_DEMO_MODE"],
            "ai_mode": app.config["AI_MODE"],
            "classifier_mode": "local",
            "emergency_number": "112",
            "supported_languages": ["en", "hi"]
        })

    # ==========================================
    # BILINGUAL FIRST AID
    # ==========================================

    @app.route("/api/first-aid")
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
    # VOICE TESTING PAGE
    # ==========================================

    @app.route("/voice-test")
    def voice_test():
        return render_template("voice_test.html")

    # ==========================================
    # SOS TESTING PAGE
    # ==========================================

    @app.route("/sos-demo")
    def sos_demo():
        return render_template("sos_demo.html")

    # ==========================================
    # EMERGENCY REPORT API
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
    # OVERSIZED UPLOAD ERROR
    # ==========================================

    @app.errorhandler(413)
    def file_too_large(error):
        return jsonify({
            "ok": False,
            "error": "Uploaded file is too large"
        }), 413

    return app


# ==========================================
# CREATE MAIN APPLICATION
# ==========================================

app = create_app()


# ==========================================
# START FLASK SERVER
# ==========================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
