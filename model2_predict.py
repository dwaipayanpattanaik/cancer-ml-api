import joblib
import pandas as pd
from pathlib import Path

MODELS_DIR = Path("models")


def predict_model2(cancer_type, stage_group=None, stage_clean=None, tumor_stage=None, age=None, smoking_status=None):
    """
    Model 2: High-Risk Hypomethylation
    Uses whichever metadata columns were used during training.
    """
    cancer_type = str(cancer_type).upper().strip()
    model_path = MODELS_DIR / f"{cancer_type}_hypomethylation.joblib"

    if not model_path.exists():
        return {
            "error": f"Missing model file: {model_path}. Run train_cancer_models_simple.py first."
        }

    model_bundle = joblib.load(model_path)

    if not isinstance(model_bundle, dict) or "pipeline" not in model_bundle:
        return {
            "error": f"Unexpected model format in {model_path}"
        }

    clf = model_bundle["pipeline"]
    threshold = model_bundle.get("q25", None)

    input_dict = {}

    # Only include fields the user actually provided.
    if stage_group is not None:
        input_dict["stage_group"] = [stage_group]
    if stage_clean is not None:
        input_dict["stage_clean"] = [stage_clean]
    if tumor_stage is not None:
        input_dict["tumor_stage"] = [tumor_stage]
    if age is not None:
        input_dict["age"] = [float(age)]
    if smoking_status is not None:
        input_dict["smoking_status"] = [smoking_status]

    if not input_dict:
        return {
            "error": "No input fields were provided for Model 2."
        }

    X = pd.DataFrame(input_dict)

    try:
        classification = clf.predict(X)[0]
        probabilities = clf.predict_proba(X)[0]
    except Exception as e:
        return {
            "error": f"Prediction failed. Your input columns likely do not match the columns used during training: {str(e)}"
        }

    predicted_label = "HIGH-RISK" if classification == 1 else "NORMAL-RISK"

    result = {
        "model": "Model 2",
        "cancer_type": cancer_type,
        "input": {k: v[0] for k, v in input_dict.items()},
        "classification": predicted_label,
        "p_normal_risk": float(probabilities[0]),
        "p_high_risk": float(probabilities[1]),
        "confidence": float(max(probabilities))
    }

    if threshold is not None:
        result["threshold_q25_reference"] = float(threshold)

    return result


if __name__ == "__main__":
    print(
        predict_model2(
            cancer_type="BRCA",
            stage_group="Stage II",
            stage_clean="Stage II", 
            age=55,
            smoking_status="Former"
        )
    )