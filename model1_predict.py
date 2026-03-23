import joblib
import pandas as pd
from pathlib import Path

MODELS_DIR = Path("models")


def predict_model1(avg_beta, cancer_type):
    """
    Model 1: Tumor vs Normal
    Input:
        avg_beta (float)
        cancer_type (str): BRCA, COAD, or LUAD
    Output:
        prediction + probabilities + confidence
    """
    cancer_type = str(cancer_type).upper().strip()
    model_path = MODELS_DIR / f"{cancer_type}_tumor_vs_normal.joblib"

    if not model_path.exists():
        return {
            "error": f"Missing model file: {model_path}. Run train_cancer_models_simple.py first."
        }

    model = joblib.load(model_path)

    X = pd.DataFrame({
        "avg_beta": [float(avg_beta)],
        "cancer_type": [cancer_type]
    })

    classification = model.predict(X)[0]
    probabilities = model.predict_proba(X)[0]
    predicted_label = "NORMAL" if classification == 0 else "TUMOR"
    confidence = float(max(probabilities))

    return {
        "model": "Model 1",
        "cancer_type": cancer_type,
        "input": {
            "avg_beta": float(avg_beta)
        },
        "classification": predicted_label,
        "p_normal": float(probabilities[0]),
        "p_tumor": float(probabilities[1]),
        "confidence": confidence
    }


if __name__ == "__main__":
    print(predict_model1(0.45, "BRCA"))