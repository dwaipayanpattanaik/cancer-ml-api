# TCGA DNA Methylation & Cancer Risk Analysis

Machine learning pipeline to analyze DNA methylation patterns in cancer tissue and predict tumor classification and high-risk hypomethylation state.

## Project Overview

This project implements two predictive models using TCGA (The Cancer Genome Atlas) breast cancer data:

**Model 1 — Tumor vs Normal Classifier**
- Predicts whether a tissue sample is tumor-like or normal based on methylation patterns
- Input: Average methylation + cancer type
- Output: Probability (0–1) of being tumor tissue

**Model 2 — High-Risk Hypomethylation Detector**
- Identifies tumors with dangerously low methylation (may lose transposable element control)
- Input: Stage group, age, smoking status (NOT methylation, to avoid label leakage)
- Output: Probability of being in high-risk low-methylation state
- Label: Bottom 25% of tumor methylation = "high-risk"

## Quick Start

### 1. Set up Virtual Environment

```powershell
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate
pip install -r requirements.txt

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Prepare Data

**Option A: Use your own metadata**
- Place metadata at `data/metadata.csv` or `data/metadata.xlsx`
- Required columns:
  - `File_ID` (UUID) — unique sample identifier
  - `Tissue_Type` or `sample_type` — 'Tumor' or 'Normal'
  - `Avg_Methylation` or `avg_beta` — methylation value (0–1)
  - `stage_group` — 'Early' or 'Late' (for Model 2)

**Option B: Generate synthetic data (for testing)**
```powershell
python src/generate_synthetic_data.py
```
Creates 100 synthetic samples with realistic methylation distributions.

### 3. Train Models

```powershell
python -m src.run_example
```

Output:
- `models/tumor_vs_normal.joblib` — Trained Model 1
- `models/hypomethylation.joblib` — Trained Model 2 + threshold

## Project Structure

```
Pyhton_Project/
├── data/
│   ├── methylation/          # (Optional) Raw methylation files
│   └── metadata.csv          # Sample metadata
├── src/
│   ├── __init__.py
│   ├── data_processing.py    # Load & prepare data
│   ├── models.py             # Model training functions
│   ├── run_example.py        # Main pipeline
│   └── generate_synthetic_data.py
├── models/                   # (Created) Trained models
├── requirements.txt          # Python dependencies
├── .gitignore
└── README.md
```

## File Descriptions

### `src/data_processing.py`
- `build_sample_table()` — Load metadata + compute methylation averages
- `compute_avg_beta_from_file()` — Read methylation file and average beta values
- Flexible separator detection (tab, comma, whitespace)

### `src/models.py`
- `train_tumor_vs_normal()` — Model 1: Logistic regression on methylation + metadata
- `train_hypomethylation_model()` — Model 2: Predict high-risk tumors (no methylation input)
- Preprocessing: Standard scaling (numeric), one-hot encoding (categorical)

### `src/run_example.py`
- Main entry point; orchestrates full pipeline
- Auto-detects CSV vs XLSX metadata
- Trains and saves both models

### `src/generate_synthetic_data.py`
- Creates realistic synthetic TCGA-style methylation files
- Generates metadata CSV/XLSX
- Useful for testing and demonstrations

## Data Format

### Methylation Files
Two-column text format (tab-separated):
```
cg000001	0.45623
cg000002	0.51234
...
```

### Metadata CSV
```
File_ID,Sample_ID,Tissue_Type,Avg_Methylation,stage_group
uuid-1,TCGA-BH-A18H-01A,Tumor,0.40,Early
uuid-2,TCGA-BH-A1F5-11A,Normal,0.51,
```

## Troubleshooting

**Model 2 has low AUC (< 0.5)**
- Many missing stage_group values? → Fill with mode or drop NaN rows
- Weak relationship between features and methylation? → Try additional features (age, smoking)
- Too few samples? → Increase sample size or use cross-validation

**Import errors?**
- Ensure you're running from project root: `python -m src.run_example`
- Virtual environment activated? Check `(venv)` in terminal prompt

## Next Steps

- Add cross-validation for robust evaluation
- Visualize methylation distributions by tissue type
- Incorporate age and smoking status into feature engineering
- Build Layer A models (population-level risk factors)
- Test on additional cancer types (COAD, LUAD)