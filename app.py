import json
import os
from pathlib import Path
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

app.config["DEMO_MODE"] = (
    os.getenv("DEMO_MODE", "true").lower() == "true"
)

app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Backend health check
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "ok": True,
        "project": "SnakeResQ AI",
        "message": "Backend is running successfully",
        "version": "1.0.0"
    })


# Application configuration
@app.route("/api/config", methods=["GET"])
def config():
    return jsonify({
        "ok": True,
        "demo_mode": app.config["DEMO_MODE"],
        "emergency_number": "112",
        "supported_languages": ["en", "hi"]
    })


# Bilingual first-aid API
@app.route("/api/first-aid", methods=["GET"])
def first_aid():
    language = request.args.get("lang", "en")

    if language not in ["en", "hi"]:
        return jsonify({
            "ok": False,
            "error": "Unsupported language"
        }), 400

    file_path = (
        Path(__file__).resolve().parent
        / "data"
        / "first_aid.json"
    )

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


# Start Flask server
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
