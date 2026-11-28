
import json
import numpy as np
from pathlib import Path
from tensorflow import keras

BASE_DIR = Path(__file__).resolve().parent

model = keras.models.load_model(
    BASE_DIR / "snake_model.keras",
    compile=False
)

with open(BASE_DIR / "class_names.json") as f:
    metadata = json.load(f)

classes = metadata["classes"]


def predict_snake(image_path):

    image = keras.utils.load_img(
        image_path,
        target_size=(224, 224),
        color_mode="rgb",
        interpolation="bilinear"
    )

    image_array = keras.utils.img_to_array(image)

    image_array = np.expand_dims(
        image_array, axis=0
    )

    scores = model.predict(
        image_array,
        verbose=0
    )[0]

    indices = np.argsort(scores)[::-1][:3]

    return {
        "candidate_species": [
            {
                "name": classes[int(i)]["name"],
                "model_score": round(float(scores[i]), 4)
            }
            for i in indices
        ],
        "identification_status": "unverified",
        "venom_risk": "undetermined",
        "clinical_use": False
    }
