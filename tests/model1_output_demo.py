"""
================================================================================
MODEL 1 OUTPUT DEMONSTRATION
================================================================================

PURPOSE:
  Demonstrate what Model 1 (Tumor vs Normal Classifier) outputs.

MODEL 1 OUTPUTS:
  1. Classification: 0 = Normal, 1 = Tumor
  2. Probabilities: [P(Normal), P(Tumor)]
  3. Confidence Score: Max probability value
  4. Prediction explanation: What the model predicted

USAGE:
  python model1_output_demo.py

OUTPUT FORMAT:
  - Cancer_Type: Which cancer type model was used (BRCA, COAD, LUAD)
  - Avg_Beta: Input methylation level
  - Predicted: Model's classification (NORMAL or TUMOR)
  - P(Normal): Probability of NORMAL classification
  - P(Tumor): Probability of TUMOR classification
  - Confidence: How confident the model is (0.0-1.0)

================================================================================
"""

import joblib
import numpy as np
import pandas as pd
from pathlib import Path


# ================================================================================
# SECTION 1: MODEL LOADING
# ================================================================================

def load_models():
    """
    Load all Model 1 classifiers from saved models.
    
    This function:
    1. Checks for each cancer type model
    2. Loads models that exist
    3. Returns dictionary of loaded models
    
    Returns:
        dict: Keys are cancer types (BRCA, COAD, LUAD), values are models
    """
    
    models = {}
    for cancer_type in ['BRCA', 'COAD', 'LUAD']:
        model_path = f'models/{cancer_type}_tumor_vs_normal.joblib'
        if Path(model_path).exists():
            models[cancer_type] = joblib.load(model_path)
            print(f"✓ Loaded {cancer_type} Model 1")
    
    return models


# ================================================================================
# SECTION 2: OUTPUT DEMONSTRATION
# ================================================================================

def demonstrate_model1_outputs():
    """
    Demonstrate Model 1 outputs with different test samples.
    
    This function:
    1. Creates diverse test samples
    2. Runs predictions on each
    3. Displays all output components
    4. Shows interpretation of outputs
    5. Calculates performance metrics
    """
    
    print("="*80)
    print("MODEL 1 OUTPUTS - TUMOR vs NORMAL CLASSIFIER")
    print("="*80)
    
    # Load models
    print("\nLoading models...")
    models = load_models()
    
    if not models:
        print("Error: No models found. Please run: python train_cancer_models_simple.py")
        return
    
    # --- Create test samples ---
    print("\nPreparing test samples...\n")
    
    test_samples = [
        {'cancer_type': 'BRCA', 'avg_beta': 0.25, 'true_label': 'Normal'},
        {'cancer_type': 'BRCA', 'avg_beta': 0.45, 'true_label': 'Tumor'},
        {'cancer_type': 'BRCA', 'avg_beta': 0.65, 'true_label': 'Tumor'},
        
        {'cancer_type': 'COAD', 'avg_beta': 0.20, 'true_label': 'Normal'},
        {'cancer_type': 'COAD', 'avg_beta': 0.30, 'true_label': 'Tumor'},
        {'cancer_type': 'COAD', 'avg_beta': 0.50, 'true_label': 'Tumor'},
        
        {'cancer_type': 'LUAD', 'avg_beta': 0.55, 'true_label': 'Normal'},
        {'cancer_type': 'LUAD', 'avg_beta': 0.70, 'true_label': 'Tumor'},
        {'cancer_type': 'LUAD', 'avg_beta': 0.85, 'true_label': 'Tumor'},
    ]
    
    results = []
    
    # --- Run predictions ---
    for sample in test_samples:
        cancer_type = sample['cancer_type']
        avg_beta = sample['avg_beta']
        true_label = sample['true_label']
        
        if cancer_type not in models:
            continue
        
        model = models[cancer_type]
        
        # Prepare input
        X = pd.DataFrame({
            'avg_beta': [avg_beta],
            'cancer_type': [cancer_type]
        })
        
        # --- Get Model 1 outputs ---
        # Output 1: Classification (0 = Normal, 1 = Tumor)
        classification = model.predict(X)[0]
        
        # Output 2: Probabilities ([P(Normal), P(Tumor)])
        probabilities = model.predict_proba(X)[0]
        
        # Output 3: Confidence Score (max probability)
        confidence = probabilities[max(0, classification)]
        
        # Output 4: Interpretation
        predicted_label = 'NORMAL' if classification == 0 else 'TUMOR'
        is_correct = (predicted_label == true_label.upper())
        
        # Store result
        results.append({
            'Cancer_Type': cancer_type,
            'Avg_Beta': f"{avg_beta:.2f}",
            'True_Label': true_label,
            'Predicted': predicted_label,
            'P(Normal)': f"{probabilities[0]:.4f}",
            'P(Tumor)': f"{probabilities[1]:.4f}",
            'Confidence': f"{confidence:.4f}",
            'Correct': 'YES' if is_correct else 'NO'
        })
    
    # --- Display results ---
    df = pd.DataFrame(results)
    
    print("="*80)
    print("MODEL 1 PREDICTIONS")
    print("="*80)
    print()
    print(df.to_string(index=False))
    
    # --- Calculate statistics ---
    print("\n" + "="*80)
    print("MODEL 1 OUTPUT STATISTICS")
    print("="*80)
    
    correct = (df['Correct'] == 'YES').sum()
    total = len(df)
    accuracy = (correct / total) * 100
    
    print(f"\nAccuracy on test samples: {accuracy:.1f}% ({correct}/{total})")
    
    print("\n[OUTPUT COMPONENTS EXPLAINED]")
    print("""
1. CLASSIFICATION (Integer: 0 or 1):
   - 0 = NORMAL (predicted as normal tissue)
   - 1 = TUMOR (predicted as tumor tissue)
   
2. PROBABILITIES (Float array: [p_normal, p_tumor]):
   - P(Normal): Probability of normal classification
   - P(Tumor): Probability of tumor classification
   - Sum always equals 1.0
   
3. CONFIDENCE (Float: 0.0-1.0):
   - Maximum probability of the predicted class
   - 0.5 = uncertain, 1.0 = very confident
   
4. INTERPRETATION:
   - High confidence: Model is sure about prediction
   - Low confidence: Model is uncertain
   - Better to consider both probabilities, not just classification
    """)
    
    print("="*80 + "\n")


# ================================================================================
# SECTION 3: MAIN
# ================================================================================

def main():
    """Main entry point."""
    demonstrate_model1_outputs()


if __name__ == '__main__':
    main()
