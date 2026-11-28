
# Indian Snake Classification Model

Architecture: EfficientNetB0
Dataset Images: 1772
Classes: 13
Internal Test Accuracy: 76.69%
Input Size: 224 x 224 RGB

## Installation

pip install -r requirements.txt

## Usage

from predict import predict_snake

result = predict_snake("snake.jpg")
print(result)

## Limitations

Educational prototype only.
Predictions are unverified.
Model scores are not calibrated probabilities.
Venom risk cannot be determined by this model.
Not intended for medical or emergency decisions.
