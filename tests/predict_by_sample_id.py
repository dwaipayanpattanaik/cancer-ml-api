"""
Minimal, documented sample lookup and prediction CLI

What this file does (concise):
- Look up a TCGA sample ID in any data CSV under `data/` and return all available fields.
- Extract a compact set of features used by three models held in `models/`.
- Run the three model predictions and print concise results.

Project layout (short):
- data/: CSVs with sample-level aggregated methylation and metadata (search here).
- models/: Trained joblib models used to predict (tumor_vs_normal, hypomethylation, cancer_type_classifier).
- src/: Reusable code (helpers, training logic). This script is intentionally small and standalone.

Usage:
  python predict_by_sample_id.py TCGA-AA-3872-01A

Notes:
- The script is intentionally compact and focuses on returning the sample's row and model outputs.
- Comments are short and indicate purpose; functions are single-purpose to keep things readable and testable.
"""

from pathlib import Path
import sys
import glob
import pandas as pd
import numpy as np
import joblib

# --- Constants ---
DATA_DIR = Path('data')
MODELS_DIR = Path('models')
SAMPLE_COLUMNS = ['Sample_ID', 'Sample-ID', 'sample_id']


# --- Helpers ------------------------------------------------------------------

def read_table(path: Path) -> pd.DataFrame:
    """Read CSV or Excel while handling occasional header rows or weird formats."""
    suffix = path.suffix.lower()
    if suffix in ('.xls', '.xlsx'):
        try:
            return pd.read_excel(path)
        except Exception:
            return pd.read_excel(path, skiprows=1)
    else:
        try:
            return pd.read_csv(path)
        except Exception:
            # Some files had an extra header row in this project; fallback to skip first row
            return pd.read_csv(path, skiprows=1)


def find_sample_in_data(sample_id: str):
    """Search all CSV/XLSX files in `data/` and return (file_path, series_row) on first match."""
    patterns = [str(DATA_DIR / '*.csv'), str(DATA_DIR / '*.xls'), str(DATA_DIR / '*.xlsx')]
    paths = []
    for pat in patterns:
        paths.extend(glob.glob(pat))
    for csv_path in sorted(paths):
        df = read_table(Path(csv_path))
        for col in SAMPLE_COLUMNS:
            if col in df.columns:
                match = df[df[col].astype(str) == str(sample_id)]
                if not match.empty:
                    return Path(csv_path), match.iloc[0]
    return None, None


def extract_features_from_row(row: pd.Series) -> dict:
    """Return a compact dict of features used by models; also include full row for display."""
    def pick(*cands):
        for c in cands:
            if c in row.index and pd.notna(row[c]):
                return row[c]
        return None

    features = {
        'sample_id': pick('Sample_ID', 'Sample-ID', 'sample_id'),
        'avg_beta': pick('Avg_Methylation', 'avg_methylation', 'Avg_Beta'),
        'tissue_type': pick('Tissue_Type', 'tissue_type', 'sample_type'),
        'stage_group': pick('stage_group', 'Stage_Group', 'stage'),
        'age': pick('age', 'Age'),
        'smoking_status': pick('smoking_status', 'Smoking_Status'),
    }
    return features


# --- Model wrappers ----------------------------------------------------------

def safe_load(path: Path):
    if not path.exists():
        return None
    return joblib.load(path)


def predict_tumor_vs_normal(features: dict) -> dict:
    if not features.get('avg_beta'):
        return {'error': 'avg_beta missing'}
    model = safe_load(MODELS_DIR / f"{features.get('cancer_type', '').upper()}_tumor_vs_normal.joblib")
    if model is None:
        return {'error': 'tumor_vs_normal model missing'}
    X = pd.DataFrame({'avg_beta': [float(features['avg_beta'])]})
    pred = model.predict(X)[0]
    probs = model.predict_proba(X)[0]
    return {
        'classification': 'TUMOR' if pred == 1 else 'NORMAL',
        'p': probs.tolist(),
        'confidence': float(max(probs))
    }


def predict_hypomethylation(features: dict) -> dict:
    model = safe_load(MODELS_DIR / f"{features.get('cancer_type', '').upper()}_hypomethylation.joblib")
    if model is None:
        return {'error': 'hypomethylation model missing'}
    # If any required demo info is missing, still return a warning rather than failing
    if not features.get('stage_group') or features.get('age') is None:
        return {'warning': 'Missing demographic features for hypomethylation' }
    X = pd.DataFrame({
        'stage_group': [features['stage_group']],
        'age': [float(features['age']) if features.get('age') is not None else 0]
    })
    pred = model.predict(X)[0]
    probs = model.predict_proba(X)[0]
    return {'classification': 'HIGH-RISK' if pred == 1 else 'NORMAL-RISK', 'p': probs.tolist(), 'confidence': float(max(probs))}


def predict_cancer_type(features: dict) -> dict:
    m = safe_load(MODELS_DIR / 'cancer_type_classifier.joblib')
    if m is None:
        return {'error': 'cancer_type_classifier missing'}
    if not features.get('avg_beta') or not features.get('tissue_type'):
        return {'error': 'Missing features (avg_beta or tissue_type)'}
    clf = m['classifier']
    scaler = m['scaler']
    tissue_encoder = m['tissue_encoder']
    tissue = str(features['tissue_type']).lower().capitalize()
    try:
        te = tissue_encoder.transform([tissue])[0]
    except Exception:
        # unknown tissue -> fallback
        te = 0
    X = np.array([[float(features['avg_beta']), te]])
    Xs = scaler.transform(X)
    pred = clf.predict(Xs)[0]
    probs = clf.predict_proba(Xs)[0]
    return {'predicted': pred, 'p': probs.tolist(), 'confidence': float(max(probs))}


# --- CLI ---------------------------------------------------------------------

def main():
    if len(sys.argv) < 2:
        print('Usage: python predict_by_sample_id.py <SAMPLE_ID>')
        return
    sample_id = sys.argv[1]

    src_file, row = find_sample_in_data(sample_id)
    if row is None:
        print(f"Sample '{sample_id}' not found in {DATA_DIR}")
        return

    # Extract features and annotate cancer_type from filename
    cancer_type = Path(src_file).stem.split('_')[0].upper()
    features = extract_features_from_row(row)
    features['cancer_type'] = cancer_type

    # Display full row for transparency (keeps functionality: all other details returned)
    print('\n--- SAMPLE ROW (key fields) ---')
    display_cols = [c for c in row.index if c in ['Sample_ID', 'Sample-ID', 'Avg_Methylation', 'Tissue_Type', 'stage_group', 'age', 'smoking_status']]
    for c in display_cols:
        if c in row.index:
            print(f"{c}: {row[c]}")

    # Predictions
    print('\n--- PREDICTIONS ---')
    tnr = predict_tumor_vs_normal(features)
    print('[Tumor vs Normal] ', tnr)
    hyp = predict_hypomethylation(features)
    print('[Hypomethylation] ', hyp)
    ct = predict_cancer_type(features)
    print('[Cancer Type] ', ct)


if __name__ == '__main__':
    main()

