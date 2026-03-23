import joblib
import numpy as np
from pathlib import Path

MODELS_DIR = Path("models")


def predict_model3(avg_methylation, tissue_type):
    """
    Model 3: Cancer Type Classifier
    Input:
        avg_methylation (float)
        tissue_type (str): Tumor or Normal
    Output:
        predicted cancer type + class probabilities
    """
    model_path = MODELS_DIR / "cancer_type_classifier.joblib"

    if not model_path.exists():
        return {
            "error": f"Missing model file: {model_path}. Run train_cancer_type_classifier.py first."
        }

    model_data = joblib.load(model_path)

    clf = model_data["classifier"]
    scaler = model_data["scaler"]
    tissue_encoder = model_data["tissue_encoder"]

    tissue_type = str(tissue_type).lower().capitalize()

    try:
        tissue_encoded = tissue_encoder.transform([tissue_type])[0]
    except Exception:
        valid = list(tissue_encoder.classes_)
        return {
            "error": f"Invalid tissue_type. Valid options: {valid}"
        }

    X = np.array([[float(avg_methylation), tissue_encoded]])
    X_scaled = scaler.transform(X)

    prediction = clf.predict(X_scaled)[0]
    probabilities = clf.predict_proba(X_scaled)[0]
    classes = list(clf.classes_)

    return {
        "model": "Model 3",
        "input": {
            "avg_methylation": float(avg_methylation),
            "tissue_type": tissue_type
        },
        "predicted_cancer_type": prediction,
        "probabilities": {cls: float(prob) for cls, prob in zip(classes, probabilities)},
        "confidence": float(max(probabilities))
    }


if __name__ == "__main__":
    print(predict_model3(0.62, "Tumor"))