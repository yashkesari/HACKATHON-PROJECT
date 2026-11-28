import importlib.util
import io
import tempfile

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageOps
from flask import Blueprint, request, jsonify, current_app


# Initialize Flask Blueprint
classifier_bp = Blueprint("local_classifier", __name__)


# Model directory
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "snake-classifier"


# Image upload limits
MAX_BYTES = 5 * 1024 * 1024
MAX_PIXELS = 16_000_000


SAFETY_NOTICE = (
    "Educational AI prediction only. "
    "Species identification is unverified. "
    "The model may misclassify unrelated images. "
    "Do not delay emergency care or approach a snake. "
    "Treatment must be determined by healthcare professionals."
)


# ==========================================
# 1. LOAD TRAINED MODEL
# ==========================================

@lru_cache(maxsize=1)
def load_classifier():

    predict_file = MODEL_DIR / "predict.py"

    spec = importlib.util.spec_from_file_location(
        "snake_predictor",
        predict_file
    )

    if spec is None or spec.loader is None:
        raise RuntimeError("Classifier unavailable")

    module = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(module)

    return module


# ==========================================
# 2. VALIDATE AND PREPARE IMAGE
# ==========================================

def prepare_image(raw):

    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("Invalid image size")

    with Image.open(io.BytesIO(raw)) as image:

        if image.format not in ["JPEG", "PNG", "WEBP"]:
            raise ValueError("Unsupported image format")

        if image.width * image.height > MAX_PIXELS:
            raise ValueError("Image dimensions too large")

        if getattr(image, "is_animated", False):
            raise ValueError("Upload a still image")

        image = ImageOps.exif_transpose(image)

        return image.convert("RGB")


# ==========================================
# 3. SNAKE IMAGE IDENTIFICATION API
# ==========================================

@classifier_bp.route(
    "/api/identify-image",
    methods=["POST"]
)
def identify_image():

    uploaded_file = request.files.get("image")

    if not uploaded_file or not uploaded_file.filename:

        return jsonify({
            "ok": False,
            "error": "No image uploaded"
        }), 400

    # Validate image
    try:

        raw = uploaded_file.stream.read(MAX_BYTES + 1)

        image = prepare_image(raw)

    except (ValueError, OSError, Image.DecompressionBombError):

        return jsonify({
            "ok": False,
            "error": "Invalid or unsupported image"
        }), 400

    # Perform local model prediction
    try:

        classifier = load_classifier()

        with tempfile.TemporaryDirectory() as folder:

            image_path = Path(folder) / "image.png"

            image.save(image_path, format="PNG")

            result = classifier.predict_snake(
                str(image_path)
            )

        return jsonify({
            "ok": True,
            "mode": "local",
            "status": "uncertain",
            "candidate_species": result["candidate_species"],
            "identification_status": "unverified",
            "clinical_use": False,
            "venom_risk": "undetermined",
            "notice": SAFETY_NOTICE
        })

    except Exception:

        current_app.logger.exception(
            "Snake classifier failed"
        )

        return jsonify({
            "ok": False,
            "error": "Local classification unavailable",
            "notice": SAFETY_NOTICE
        }), 503