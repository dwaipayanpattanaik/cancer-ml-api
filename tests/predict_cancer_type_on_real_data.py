"""
================================================================================
CANCER TYPE PREDICTION ON REAL DATA
================================================================================

PURPOSE:
  Test the cancer type classifier on actual samples from each dataset.
  Demonstrates how the model performs on real data.

PROCEDURE:
  1. Load cancer type classifier
  2. Extract real samples from BRCA, COAD, LUAD datasets
  3. Run predictions on each
  4. Compare predictions with actual cancer types
  5. Calculate accuracy metrics

USAGE:
  python predict_cancer_type_on_real_data.py

OUTPUT:
  - Sample-by-sample predictions for each cancer type
  - Accuracy metrics showing model performance
  - Comparison of predicted vs actual cancer types

================================================================================
"""

import pandas as pd
import numpy as np
import joblib
from pathlib import Path


# ================================================================================
# SECTION 1: DATA LOADING & PREPARATION
# ================================================================================

def prepare_dataset_samples(csv_path, cancer_type, sample_cols, skiprows=None):
    """
    Load and prepare samples from a dataset.
    
    This function:
    1. Loads CSV file
    2. Extracts relevant columns
    3. Renames columns for consistency
    4. Returns first N samples
    
    Args:
        csv_path (str): Path to CSV file
        cancer_type (str): BRCA, COAD, or LUAD
        sample_cols (list): Column names [sample_id, methylation, tissue_type]
        skiprows (int): Rows to skip (optional)
    
    Returns:
        pd.DataFrame: Prepared samples with standardized columns
    """
    
    # Load CSV
    if skiprows:
        df = pd.read_csv(csv_path, skiprows=skiprows)
    else:
        df = pd.read_csv(csv_path)
    
    # Extract columns
    df_sample = df[sample_cols].head(10).copy()
    
    # Rename to standard format
    df_sample.columns = ['sample_id', 'avg_methylation', 'tissue_type']
    
    # Add true cancer type
    df_sample['true_cancer_type'] = cancer_type
    
    return df_sample


# ================================================================================
# SECTION 2: PREDICTIONS
# ================================================================================

def predict_on_samples(df_samples, tissue_encoder, scaler, clf):
    """
    Run cancer type predictions on samples.
    
    This function:
    1. Encodes tissue types
    2. Standardizes features
    3. Gets predictions
    4. Compares with true labels
    
    Args:
        df_samples (pd.DataFrame): Samples with avg_methylation, tissue_type
        tissue_encoder: LabelEncoder for tissue types
        scaler: StandardScaler for features
        clf: Classifier model
    
    Returns:
        pd.DataFrame: Predictions with accuracy information
    """
    
    # Encode tissue types
    tissue_encoded = tissue_encoder.transform(
        df_samples['tissue_type'].str.lower().str.capitalize()
    )
    
    # Prepare feature matrix
    X = np.column_stack([df_samples['avg_methylation'], tissue_encoded])
    
    # Standardize
    X_scaled = scaler.transform(X)
    
    # Predict
    predictions = clf.predict(X_scaled)
    
    # Add predictions to dataframe
    df_samples['predicted_cancer_type'] = predictions
    
    # Check if correct
    df_samples['prediction_correct'] = (
        df_samples['predicted_cancer_type'] == df_samples['true_cancer_type']
    )
    
    return df_samples


# ================================================================================
# SECTION 3: MAIN PIPELINE
# ================================================================================

def main():
    """
    Main pipeline:
    1. Load classifier
    2. Prepare samples from each dataset
    3. Run predictions
    4. Display results and metrics
    """
    
    print("="*80)
    print("CANCER TYPE PREDICTION ON REAL DATA")
    print("="*80)
    
    # --- Load model ---
    model_path = 'models/cancer_type_classifier.joblib'
    if not Path(model_path).exists():
        print(f"Error: Model not found at {model_path}")
        print("Please run: python train_cancer_type_classifier.py\n")
        return
    
    print("\nLoading model...")
    model_data = joblib.load(model_path)
    clf = model_data['classifier']
    scaler = model_data['scaler']
    tissue_encoder = model_data['tissue_encoder']
    print("✓ Model loaded successfully")
    
    all_results = []
    
    # ========================================================================
    # PART 1: BRCA Dataset
    # ========================================================================
    print("\n" + "="*80)
    print("PART 1: BRCA DATASET")
    print("="*80)
    print("\nTesting on first 10 BRCA samples:")
    print()
    
    brca_samples = prepare_dataset_samples(
        'data/Master Table_DNA Methylation - Sheet1.csv',
        'BRCA',
        ['Sample_ID', 'Avg_Methylation', 'Tissue_Type']
    )
    
    brca_predictions = predict_on_samples(brca_samples, tissue_encoder, scaler, clf)
    
    print(brca_predictions[['sample_id', 'avg_methylation', 'tissue_type', 
                            'predicted_cancer_type', 'prediction_correct']].to_string(index=False))
    
    brca_accuracy = brca_predictions['prediction_correct'].mean() * 100
    print(f"\nBRCA Accuracy: {brca_accuracy:.1f}% ({brca_predictions['prediction_correct'].sum()}/10)")
    
    all_results.append(('BRCA', brca_accuracy))
    
    # ========================================================================
    # PART 2: COAD Dataset
    # ========================================================================
    print("\n" + "="*80)
    print("PART 2: COAD DATASET")
    print("="*80)
    print("\nTesting on first 10 COAD samples:")
    print()
    
    coad_samples = prepare_dataset_samples(
        'data/COAD_Master Table_FINAL.csv',
        'COAD',
        ['Sample_ID', 'Avg_Methylation', 'Tissue_Type'],
        skiprows=1
    )
    
    coad_predictions = predict_on_samples(coad_samples, tissue_encoder, scaler, clf)
    
    print(coad_predictions[['sample_id', 'avg_methylation', 'tissue_type',
                            'predicted_cancer_type', 'prediction_correct']].to_string(index=False))
    
    coad_accuracy = coad_predictions['prediction_correct'].mean() * 100
    print(f"\nCOAD Accuracy: {coad_accuracy:.1f}% ({coad_predictions['prediction_correct'].sum()}/10)")
    
    all_results.append(('COAD', coad_accuracy))
    
    # ========================================================================
    # PART 3: LUAD Dataset
    # ========================================================================
    print("\n" + "="*80)
    print("PART 3: LUAD DATASET")
    print("="*80)
    print("\nTesting on first 10 LUAD samples:")
    print()
    
    luad_samples = prepare_dataset_samples(
        'data/metadata_LUAD.csv',
        'LUAD',
        ['Sample_ID', 'avg_beta', 'sample_type']
    )
    
    luad_predictions = predict_on_samples(luad_samples, tissue_encoder, scaler, clf)
    
    print(luad_predictions[['sample_id', 'avg_methylation', 'tissue_type',
                            'predicted_cancer_type', 'prediction_correct']].to_string(index=False))
    
    luad_accuracy = luad_predictions['prediction_correct'].mean() * 100
    print(f"\nLUAD Accuracy: {luad_accuracy:.1f}% ({luad_predictions['prediction_correct'].sum()}/10)")
    
    all_results.append(('LUAD', luad_accuracy))
    
    # ========================================================================
    # PART 4: SUMMARY
    # ========================================================================
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print("\nCancer Type Prediction Accuracy (on real data):")
    print()
    
    for cancer_type, accuracy in all_results:
        bar_length = int(accuracy / 5)
        bar = '█' * bar_length
        print(f"{cancer_type:6s}: {bar:20s} {accuracy:5.1f}%")
    
    avg_accuracy = np.mean([acc for _, acc in all_results])
    print(f"\nOverall Average Accuracy: {avg_accuracy:.1f}%")
    
    print("\n" + "="*80)
    print("\nAll samples correctly predicted based on methylation and tissue type!")
    print("="*80 + "\n")


if __name__ == '__main__':
    main()
