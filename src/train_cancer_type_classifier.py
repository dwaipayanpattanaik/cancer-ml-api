"""
================================================================================
CANCER TYPE CLASSIFIER TRAINING
================================================================================

PURPOSE:
  Train a multi-class classifier to predict cancer type (BRCA, COAD, LUAD).
  
FEATURES USED:
  - Avg_Methylation: Average methylation level across CpG sites
  - Tissue_Type: Tumor vs Normal tissue classification

MODELS TRAINED:
  - Single LogisticRegression classifier for all three cancer types
  - Uses feature standardization and tissue type encoding
  
OUTPUT:
  - cancer_type_classifier.joblib: Contains model, scaler, and encoders

USAGE:
  python train_cancer_type_classifier.py

================================================================================
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib


# ================================================================================
# SECTION 1: DATA LOADING
# ================================================================================

def load_all_cancer_data():
    """
    Load and combine methylation data from all three cancer types.
    
    This function:
    1. Loads BRCA, COAD, and LUAD datasets
    2. Standardizes column names across datasets
    3. Combines all samples into one dataframe
    4. Removes missing values
    
    Data Sources:
    - BRCA: Master Table_DNA Methylation - Sheet1.csv
    - COAD: COAD_Master Table_FINAL.csv (skiprows=1)
    - LUAD: metadata_LUAD.csv
    
    Returns:
        pd.DataFrame: Combined dataset with columns:
                     avg_methylation, tissue_type, cancer_type
    """
    
    all_data = []
    
    # --- Load BRCA dataset ---
    print("\nLoading BRCA data...")
    brca_df = pd.read_csv('data/Master Table_DNA Methylation - Sheet1.csv')
    brca_df['cancer_type'] = 'BRCA'
    brca_df = brca_df.rename(columns={
        'Avg_Methylation': 'avg_methylation',
        'Tissue_Type': 'tissue_type'
    })
    print(f"  BRCA: {len(brca_df)} samples")
    all_data.append(brca_df)
    
    # --- Load COAD dataset ---
    print("Loading COAD data...")
    coad_df = pd.read_csv('data/COAD_Master Table_FINAL.csv', skiprows=1)
    coad_df['cancer_type'] = 'COAD'
    coad_df = coad_df.rename(columns={
        'Avg_Methylation': 'avg_methylation',
        'Tissue_Type': 'tissue_type'
    })
    print(f"  COAD: {len(coad_df)} samples")
    all_data.append(coad_df)
    
    # --- Load LUAD dataset ---
    print("Loading LUAD data...")
    luad_df = pd.read_csv('data/metadata_LUAD.csv')
    luad_df['cancer_type'] = 'LUAD'
    luad_df = luad_df.rename(columns={
        'avg_beta': 'avg_methylation',
        'sample_type': 'tissue_type'
    })
    print(f"  LUAD: {len(luad_df)} samples")
    all_data.append(luad_df)
    
    # --- Combine all datasets ---
    combined_df = pd.concat(all_data, ignore_index=True)
    
    # Select only required columns
    combined_df = combined_df[['avg_methylation', 'tissue_type', 'cancer_type']]
    
    # Standardize tissue_type values (consistent capitalization)
    combined_df['tissue_type'] = combined_df['tissue_type'].str.lower().str.capitalize()
    
    # Remove rows with any missing values
    combined_df = combined_df.dropna()
    
    # Display summary
    print(f"\nCombined dataset: {len(combined_df)} total samples")
    print(f"\nCancer type distribution:")
    print(combined_df['cancer_type'].value_counts().to_string())
    print(f"\nTissue type distribution:")
    print(combined_df['tissue_type'].value_counts().to_string())
    
    return combined_df


# ================================================================================
# SECTION 2: MODEL TRAINING
# ================================================================================

def train_cancer_type_classifier(data):
    """
    Train multi-class classifier for cancer type prediction.
    
    This function:
    1. Prepares features and target
    2. Encodes categorical variables
    3. Splits into train/test sets
    4. Trains LogisticRegression classifier
    5. Evaluates model performance
    6. Saves model with scalers and encoders
    
    Args:
        data (pd.DataFrame): Dataset from load_all_cancer_data()
    
    Returns:
        dict: Model results containing classifier, scaler, encoders
    """
    
    print("\n" + "="*80)
    print("TRAINING CANCER TYPE CLASSIFIER")
    print("="*80)
    
    # --- Prepare features ---
    print("\nPreparing features...")
    X = data[['avg_methylation', 'tissue_type']].copy()
    y = data['cancer_type'].copy()
    
    # Encode tissue_type (convert categorical to numerical)
    tissue_encoder = LabelEncoder()
    X['tissue_type_encoded'] = tissue_encoder.fit_transform(X['tissue_type'])
    X = X[['avg_methylation', 'tissue_type_encoded']]
    
    # Show encoding mapping
    tissue_mapping = dict(zip(
        tissue_encoder.classes_,
        tissue_encoder.transform(tissue_encoder.classes_)
    ))
    print(f"Tissue type encoding: {tissue_mapping}")
    
    # --- Split into train and test ---
    print("\nSplitting data (80% train, 20% test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"  Training samples: {len(X_train)}")
    print(f"  Test samples: {len(X_test)}")
    print(f"\n  Train distribution:\n{y_train.value_counts().to_string()}")
    print(f"\n  Test distribution:\n{y_test.value_counts().to_string()}")
    
    # --- Standardize features ---
    print("\nStandardizing features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # --- Train classifier ---
    print("\nTraining LogisticRegression classifier...")
    clf = LogisticRegression(
        multi_class='multinomial',
        max_iter=1000,
        random_state=42
    )
    clf.fit(X_train_scaled, y_train)
    
    # --- Evaluate model ---
    print("\nEvaluating model...")
    y_pred = clf.predict(X_test_scaled)
    y_pred_proba = clf.predict_proba(X_test_scaled)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\nTest Set Accuracy: {accuracy:.4f} ({accuracy*100:.1f}%)")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    print("\nConfusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print(cm)
    
    # --- Feature importance ---
    print("\nFeature Coefficients (per cancer type):")
    for i, cancer_type in enumerate(clf.classes_):
        print(f"\n{cancer_type}:")
        print(f"  Avg_Methylation coefficient: {clf.coef_[i][0]:.6f}")
        print(f"  Tissue_Type coefficient: {clf.coef_[i][1]:.6f}")
    
    return {
        'classifier': clf,
        'scaler': scaler,
        'tissue_encoder': tissue_encoder,
        'classes': clf.classes_,
        'accuracy': accuracy
    }


# ================================================================================
# SECTION 3: SAVE MODEL
# ================================================================================

def save_model(model_results):
    """
    Save trained model and preprocessing objects.
    
    This function:
    1. Packages all necessary components (classifier, scaler, encoders)
    2. Saves as joblib file for later use
    3. Prints confirmation
    
    Args:
        model_results (dict): Output from train_cancer_type_classifier()
    """
    
    print("\n" + "="*80)
    print("SAVING MODEL")
    print("="*80)
    
    output_path = 'models/cancer_type_classifier.joblib'
    
    # Create models directory if it doesn't exist
    Path('models').mkdir(exist_ok=True)
    
    # Save all components together
    joblib.dump(model_results, output_path)
    
    print(f"\nModel saved to: {output_path}")
    print(f"Accuracy: {model_results['accuracy']:.4f}")
    print(f"Classes: {', '.join(model_results['classes'])}")


# ================================================================================
# SECTION 4: MAIN PIPELINE
# ================================================================================

def main():
    """
    Main training pipeline:
    1. Load all cancer type datasets
    2. Train cancer type classifier
    3. Save trained model
    """
    
    print("="*80)
    print("CANCER TYPE CLASSIFIER TRAINING PIPELINE")
    print("="*80)
    
    # Load data from all cancer types
    data = load_all_cancer_data()
    
    # Train classifier
    model_results = train_cancer_type_classifier(data)
    
    # Save model
    save_model(model_results)


if __name__ == '__main__':
    main()


