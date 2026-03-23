"""
================================================================================
TRAIN CANCER-SPECIFIC MODELS (Model 1 & Model 2)
================================================================================

PURPOSE:
  Train predictive models for three cancer types: BRCA, COAD, LUAD
  - Model 1: Tumor vs Normal Classifier (tissue classification)
  - Model 2: High-Risk Hypomethylation Detector (risk stratification)

DATA SOURCES:
  BRCA: Master Table_DNA Methylation - Sheet1.csv (73 samples)
  COAD: COAD_Master Table_FINAL.csv (59 samples)
  LUAD: metadata_LUAD.csv (33 samples)

OUTPUT:
  Trained models saved in models/ directory:
  - {CANCER_TYPE}_tumor_vs_normal.joblib
  - {CANCER_TYPE}_hypomethylation.joblib

USAGE:
  python train_cancer_models_simple.py

================================================================================
"""

import pandas as pd
from pathlib import Path
from models import train_tumor_vs_normal, train_hypomethylation_model


# ================================================================================
# SECTION 1: DATA LOADING & PREPARATION
# ================================================================================

def prepare_cancer_data(cancer_type, metadata_path):
    """
    Load cancer-type specific CSV and standardize columns.
    
    This function:
    1. Reads the CSV file (handles row skip for COAD)
    2. Standardizes column names across different file formats
    3. Validates tissue type and methylation data
    4. Adds cancer_type identifier
    
    Args:
        cancer_type (str): 'BRCA', 'COAD', or 'LUAD'
        metadata_path (str): Path to CSV file
    
    Returns:
        pd.DataFrame: Cleaned dataframe with columns:
                     avg_beta, sample_type, cancer_type
    """
    
    print(f"\n{'='*70}")
    print(f"[{cancer_type}] LOADING & PREPARING DATA")
    print(f"{'='*70}")
    
    # --- LOAD CSV FILE ---
    if cancer_type == 'COAD':
        # COAD file has a title row in row 0 that needs to be skipped
        df = pd.read_csv(metadata_path, skiprows=1)
    else:
        df = pd.read_csv(metadata_path)
    
    print(f"Loaded: {len(df)} samples, {len(df.columns)} columns")
    
    # --- STANDARDIZE COLUMN NAMES ---
    # Different CSV files use different column naming conventions
    rename_mapping = {
        # Methylation columns (different naming across files)
        'Avg_Methylation': 'avg_beta',
        'avg_methylation': 'avg_beta',
        'avg_beta': 'avg_beta',
        # Tissue type columns
        'Tissue_Type': 'sample_type',
        'tissue_type': 'sample_type',
        'sample_type': 'sample_type',
        # ID columns
        'Sample_ID': 'Sample_ID',
        'sample_id': 'Sample_ID',
        'File_ID (UUID)': 'File_ID',
    }
    
    df = df.rename(columns=rename_mapping)
    print("Standardized column names")
    
    # --- NORMALIZE TISSUE TYPE VALUES ---
    # Convert to consistent format (Title case)
    if 'sample_type' in df.columns:
        df['sample_type'] = df['sample_type'].str.lower().str.capitalize()
    
    # --- ADD CANCER_TYPE IDENTIFIER ---
    if 'cancer_type' not in df.columns:
        df['cancer_type'] = cancer_type
    
    # --- DISPLAY SUMMARY ---
    if 'sample_type' in df.columns:
        normal_count = (df['sample_type'] == 'Normal').sum()
        tumor_count = (df['sample_type'] == 'Tumor').sum()
        print(f"Samples: Normal={normal_count}, Tumor={tumor_count}")
    
    if 'avg_beta' in df.columns:
        methylation_available = df['avg_beta'].notna().sum()
        print(f"Methylation values: {methylation_available} samples available")
    
    return df


# ================================================================================
# SECTION 2: MODEL TRAINING
# ================================================================================

def train_cancer_type(cancer_type, metadata_path):
    """
    Train Model 1 and Model 2 for a specific cancer type.
    
    This function:
    1. Prepares data for the cancer type
    2. Trains Model 1: Tumor vs Normal classifier
    3. Trains Model 2: High-risk hypomethylation detector
    4. Saves both models as joblib files
    
    Args:
        cancer_type (str): 'BRCA', 'COAD', or 'LUAD'
        metadata_path (str): Path to CSV file
    
    Returns:
        bool: True if both models trained successfully
    """
    
    print(f"\n{'='*70}")
    print(f"[{cancer_type}] TRAINING MODELS")
    print(f"{'='*70}")
    
    # --- PREPARE DATA ---
    samples = prepare_cancer_data(cancer_type, metadata_path)
    
    # Validate data
    if samples.empty:
        print("ERROR: No data loaded")
        return False
    
    if 'avg_beta' not in samples.columns or 'sample_type' not in samples.columns:
        print("ERROR: Missing required columns")
        return False
    
    # --- MODEL 1: TUMOR vs NORMAL CLASSIFIER ---
    print(f"\n[MODEL 1] Training Tumor vs Normal Classifier")
    print("  Input: avg_beta (methylation)")
    print("  Output: 0 (Normal) or 1 (Tumor)")
    print("  Purpose: Classify tissue samples")
    
    model1_path = f'models/{cancer_type}_tumor_vs_normal.joblib'
    try:
        train_tumor_vs_normal(samples, out_path=model1_path)
        print(f"  Status: SUCCESS - saved to {model1_path}")
    except Exception as e:
        print(f"  Status: FAILED - {e}")
        return False
    
    # --- MODEL 2: HIGH-RISK HYPOMETHYLATION DETECTOR ---
    print(f"\n[MODEL 2] Training High-Risk Hypomethylation Detector")
    print("  Input: Demographics (stage, age, smoking)")
    print("  Output: 0 (Normal-risk) or 1 (High-risk)")
    print("  Purpose: Identify tumors with low methylation")
    
    # Find available demographic features
    available_features = [c for c in [
        'stage_group', 'stage_clean', 'tumor_stage',
        'age', 'smoking_status'
    ] if c in samples.columns]
    
    if not available_features:
        print("  WARNING: No demographic features found - skipping Model 2")
        return True
    
    model2_path = f'models/{cancer_type}_hypomethylation.joblib'
    try:
        model2, threshold = train_hypomethylation_model(
            samples,
            available_features,
            out_path=model2_path
        )
        print(f"  Status: SUCCESS - saved to {model2_path}")
        print(f"  High-risk threshold (Q1): {threshold:.3f}")
    except Exception as e:
        print(f"  Status: FAILED - {e}")
        return False
    
    print(f"\n[{cancer_type}] Training Complete!")
    return True


# ================================================================================
# SECTION 3: MAIN PIPELINE
# ================================================================================

def main():
    """
    Main pipeline to train models for all cancer types.
    
    Workflow:
    1. Define cancer types and data file paths
    2. For each cancer type:
       a. Load and prepare data
       b. Train Model 1 (Tumor vs Normal)
       c. Train Model 2 (High-Risk Detector)
    3. Display summary of results
    """
    
    print("="*70)
    print("MULTI-CANCER TRAINING PIPELINE")
    print("="*70)
    print("\nTraining Model 1 & Model 2 for BRCA, COAD, LUAD\n")
    
    # --- STEP 1: Define data sources ---
    cancer_data_sources = [
        ('BRCA', 'data/Master Table_DNA Methylation - Sheet1.csv'),
        ('COAD', 'data/COAD_Master Table_FINAL.csv'),
        ('LUAD', 'data/metadata_LUAD.csv'),
    ]
    
    training_results = {}
    
    # --- STEP 2: Train models for each cancer type ---
    for cancer_type, csv_path in cancer_data_sources:
        # Check if data file exists
        if not Path(csv_path).exists():
            print(f"\nWARNING: File not found - {csv_path}")
            training_results[cancer_type] = 'SKIPPED'
            continue
        
        # Train models
        try:
            success = train_cancer_type(cancer_type, csv_path)
            training_results[cancer_type] = 'SUCCESS' if success else 'FAILED'
        except Exception as e:
            training_results[cancer_type] = f'ERROR: {str(e)[:40]}'
    
    # --- STEP 3: Display summary ---
    print(f"\n{'='*70}")
    print("TRAINING SUMMARY")
    print(f"{'='*70}")
    
    for cancer_type, status in training_results.items():
        if status == 'SUCCESS':
            symbol = '[✓]'
        elif status == 'SKIPPED':
            symbol = '[⊘]'
        else:
            symbol = '[✗]'
        print(f"{symbol} {cancer_type}: {status}")
    
    print(f"{'='*70}\n")
    print("Models saved in models/ directory")
    print("Ready for predictions!\n")


# ================================================================================
# ENTRY POINT
# ================================================================================

if __name__ == '__main__':
    main()
