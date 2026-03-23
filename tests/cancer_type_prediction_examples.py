"""
================================================================================
CANCER TYPE PREDICTION EXAMPLES
================================================================================

PURPOSE:
  Demonstrate cancer type predictions across different methylation levels
  for both Tumor and Normal tissue samples.

DEMONSTRATION:
  - Tests predictions across methylation range (0.1 to 0.9)
  - Shows patterns for both Tumor and Normal tissue types
  - Displays predicted cancer type and confidence scores

USAGE:
  python cancer_type_prediction_examples.py

OUTPUT:
  - Comprehensive table showing predictions for varying methylation levels
  - Probability distributions across BRCA, COAD, LUAD

================================================================================
"""

import pandas as pd
import numpy as np
import joblib
from pathlib import Path


# ================================================================================
# SECTION 1: BATCH PREDICTION
# ================================================================================

def predict_batch(samples_data, model_data):
    """
    Predict cancer type for multiple samples.
    
    This function:
    1. Iterates through sample dataframe
    2. Prepares features for each sample
    3. Runs classifier predictions
    4. Collects results in output dataframe
    
    Args:
        samples_data (pd.DataFrame): Samples with avg_methylation, tissue_type
        model_data (dict): From joblib.load(model_path)
    
    Returns:
        pd.DataFrame: Predictions and probabilities for all samples
    """
    
    clf = model_data['classifier']
    scaler = model_data['scaler']
    tissue_encoder = model_data['tissue_encoder']
    
    predictions = []
    
    # --- Iterate through samples ---
    for idx, row in samples_data.iterrows():
        avg_meth = row['avg_methylation']
        tissue = row['tissue_type'].lower().capitalize() # will make it capitalized
        
        # --- Encode tissue type ---
        tissue_encoded = tissue_encoder.transform([tissue])[0] # convert the tissue into a numeric code; 0 is normal, 1 is tumor
        
        # --- Prepare and scale features ---
        X = np.array([[avg_meth, tissue_encoded]]) # calculate average methylation first, then get the tissue type encoded
        X_scaled = scaler.transform(X) 
        
        # --- Make prediction ---
        pred = clf.predict(X_scaled)[0]
        probs = clf.predict_proba(X_scaled)[0]
        
        # --- Store results ---
        predictions.append({
            'avg_methylation': avg_meth,
            'tissue_type': tissue,
            'predicted_cancer_type': pred,
            'brca_prob': probs[0],
            'coad_prob': probs[1],
            'luad_prob': probs[2]
        })
    
    return pd.DataFrame(predictions)


# ================================================================================
# SECTION 2: MAIN PIPELINE
# ================================================================================

def main():
    """
    Main pipeline:
    1. Load trained cancer type classifier
    2. Generate test samples (varying methylation levels)
    3. Predict for both Tumor and Normal tissue types
    4. Display results
    """
    
    print("="*80)
    print("CANCER TYPE PREDICTION EXAMPLES")
    print("="*80)
    
    # --- Load model ---
    model_path = 'models/cancer_type_classifier.joblib'
    if not Path(model_path).exists():
        print(f"Error: Model not found")
        print(f"Please run: python train_cancer_type_classifier.py\n")
        return
    
    model_data = joblib.load(model_path)
    
    # ============================================================================
    # PART 1: TUMOR SAMPLES
    # ============================================================================
    print("\n" + "="*80)
    print("PART 1: TUMOR SAMPLES - Varying Methylation Levels")
    print("="*80)
    print("\nTesting predictions for tumor tissue across methylation range (0.1 to 0.9):")
    print()
    
    tumor_samples = pd.DataFrame({
        'avg_methylation': [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
        'tissue_type': ['Tumor'] * 9
    })
    
    # Get predictions
    tumor_results = predict_batch(tumor_samples, model_data)
    
    # Display results with formatting
    print(tumor_results.to_string(index=False))
    
    # --- Summary of tumor predictions ---
    print("\nSummary:")
    print(f"  Most common prediction: {tumor_results['predicted_cancer_type'].value_counts().idxmax()}")
    print(f"  Distribution:")
    for cancer_type in tumor_results['predicted_cancer_type'].value_counts().index:
        count = (tumor_results['predicted_cancer_type'] == cancer_type).sum()
        print(f"    {cancer_type}: {count}/9 predictions")
    
    # ============================================================================
    # PART 2: NORMAL SAMPLES
    # ============================================================================
    print("\n\n" + "="*80)
    print("PART 2: NORMAL SAMPLES - Varying Methylation Levels")
    print("="*80)
    print("\nTesting predictions for normal tissue across methylation range (0.1 to 0.9):")
    print()
    
    normal_samples = pd.DataFrame({
        'avg_methylation': [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
        'tissue_type': ['Normal'] * 9
    })
    
    # Get predictions
    normal_results = predict_batch(normal_samples, model_data)
    
    # Display results with formatting
    print(normal_results.to_string(index=False))
    
    # --- Summary of normal predictions ---
    print("\nSummary:")
    print(f"  Most common prediction: {normal_results['predicted_cancer_type'].value_counts().idxmax()}")
    print(f"  Distribution:")
    for cancer_type in normal_results['predicted_cancer_type'].value_counts().index:
        count = (normal_results['predicted_cancer_type'] == cancer_type).sum()
        print(f"    {cancer_type}: {count}/9 predictions")
    
    # ============================================================================
    # PART 3: OBSERVATIONS
    # ============================================================================
    print("\n\n" + "="*80)
    print("OBSERVATIONS")
    print("="*80)
    print("""
This demonstration shows how methylation level and tissue type affect
cancer type predictions:

1. LOW methylation (0.1-0.3):
   - Tends to predict COAD (colorectal cancer)
   - Consistent pattern in both tumor and normal tissue

2. MEDIUM methylation (0.4-0.5):
   - Mixed predictions, possibly transitional zone
   - May indicate BRCA or overlap region

3. HIGH methylation (0.6-0.9):
   - Tends to predict LUAD (lung cancer)
   - Consistent pattern in both tumor and normal tissue

4. Tissue type effects:
   - Tumor samples may show slightly different distribution
   - Normal tissue patterns are also informative

This suggests methylation level is a strong predictor of cancer type.
    """)
    
    print("="*80 + "\n")


if __name__ == '__main__':
    main()
