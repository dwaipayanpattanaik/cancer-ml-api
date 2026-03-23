"""
================================================================================
CANCER TYPE PREDICTOR
================================================================================

PURPOSE:
  Predict cancer type (BRCA, COAD, or LUAD) based on methylation and tissue type.

FEATURES USED:
  - Avg_Methylation: Average methylation level (0.0-1.0)
  - Tissue_Type: Tumor or Normal tissue classification

MODES:
  - Interactive: python predict_cancer_type.py
  - Single prediction: python predict_cancer_type.py <methylation> <tissue_type>

EXAMPLES:
  python predict_cancer_type.py 0.35 tumor
  python predict_cancer_type.py 0.65 normal

================================================================================
"""

import sys
import numpy as np
import joblib
from pathlib import Path


# ================================================================================
# SECTION 1: MODEL LOADING
# ================================================================================

def load_model():
    """
    Load the pre-trained cancer type classifier.
    
    This function:
    1. Checks if model file exists
    2. Loads classifier, scaler, and encoders
    3. Returns all components for prediction
    
    Returns:
        dict: Contains classifier, scaler, tissue_encoder, and class labels
    
    Raises:
        sys.exit(1): If model file not found
    """
    
    model_path = 'models/cancer_type_classifier.joblib'
    
    if not Path(model_path).exists():
        print(f"Error: Model not found at {model_path}")
        print("Please run: python train_cancer_type_classifier.py\n")
        sys.exit(1)
    
    model_data = joblib.load(model_path)
    return model_data


# ================================================================================
# SECTION 2: PREDICTION
# ================================================================================

def predict_cancer_type(avg_methylation, tissue_type, model_data):
    """
    Predict cancer type for a single sample.
    
    This function:
    1. Validates tissue_type
    2. Encodes categorical features
    3. Standardizes numerical features
    4. Runs classifier prediction
    5. Returns predicted class and probabilities
    
    Args:
        avg_methylation (float): Methylation value (0.0-1.0)
        tissue_type (str): 'Tumor' or 'Normal'
        model_data (dict): From load_model()
    
    Returns:
        tuple: (prediction, probabilities, class_labels)
    
    Raises:
        ValueError: If tissue_type is invalid
    """
    
    clf = model_data['classifier']
    scaler = model_data['scaler']
    tissue_encoder = model_data['tissue_encoder']
    
    try:
        # --- Encode tissue type ---
        tissue_encoded = tissue_encoder.transform([tissue_type.lower().capitalize()])[0]
        
        # --- Prepare feature vector ---
        X = np.array([[avg_methylation, tissue_encoded]])
        
        # --- Standardize features ---
        X_scaled = scaler.transform(X)
        
        # --- Run prediction ---
        prediction = clf.predict(X_scaled)[0]
        probabilities = clf.predict_proba(X_scaled)[0]
        
        return prediction, probabilities, clf.classes_
        
    except ValueError as e:
        valid_types = ', '.join(tissue_encoder.classes_)
        print(f"Error: Invalid tissue type. Valid types: {valid_types}")
        raise


# ================================================================================
# SECTION 3: USER INTERFACE
# ================================================================================

def interactive_mode(model_data):
    """
    Run in interactive mode for repeated predictions.
    
    This function:
    1. Prompts user for methylation and tissue type
    2. Validates input
    3. Displays predictions
    4. Repeats until user quits
    """
    
    print("\n[INTERACTIVE MODE]")
    print("Enter samples to predict (type 'quit' to exit)\n")
    
    while True:
        try:
            # --- Get methylation input ---
            avg_meth = input("Enter Avg_Methylation (0.0-1.0): ").strip()
            if avg_meth.lower() == 'quit':
                break
            
            # --- Get tissue type input ---
            tissue = input("Enter Tissue_Type (Tumor/Normal): ").strip()
            if tissue.lower() == 'quit':
                break
            
            # --- Convert to float ---
            avg_meth = float(avg_meth)
            
            # --- Validate range ---
            if not (0 <= avg_meth <= 1):
                print("Error: Avg_Methylation must be between 0 and 1\n")
                continue
            
            # --- Get prediction ---
            prediction, probs, cancer_types = predict_cancer_type(
                avg_meth, tissue, model_data
            )
            
            # --- Display results ---
            print(f"\nPredicted Cancer Type: {prediction}")
            print("Probabilities:")
            for cancer_type, prob in zip(cancer_types, probs):
                print(f"  {cancer_type}: {prob:.4f} ({prob*100:.1f}%)")
            print()
            
        except ValueError as e:
            print("Error: Invalid input format\n")
            continue


def single_prediction_mode(avg_methylation, tissue_type, model_data):
    """
    Run single prediction and exit.
    
    This function:
    1. Validates input parameters
    2. Runs prediction
    3. Displays results
    
    Args:
        avg_methylation (str): Methylation value as string
        tissue_type (str): Tissue type
        model_data (dict): From load_model()
    """
    
    try:
        # --- Convert and validate methylation ---
        avg_meth = float(avg_methylation)
        
        if not (0 <= avg_meth <= 1):
            print("Error: Avg_Methylation must be between 0 and 1\n")
            sys.exit(1)
        
        # --- Get prediction ---
        prediction, probs, cancer_types = predict_cancer_type(
            avg_meth, tissue_type, model_data
        )
        
        # --- Display results ---
        print(f"\n[PREDICTION RESULTS]")
        print(f"Input: Avg_Methylation={avg_meth}, Tissue_Type={tissue_type}")
        print(f"\nPredicted Cancer Type: {prediction}")
        print("\nProbabilities:")
        for cancer_type, prob in zip(cancer_types, probs):
            print(f"  {cancer_type}: {prob:.4f} ({prob*100:.1f}%)")
        print()
        
    except ValueError:
        print("Error: Avg_Methylation must be a number")
        print("Usage: python predict_cancer_type.py <avg_methylation> <tissue_type>")
        sys.exit(1)


# ================================================================================
# SECTION 4: MAIN
# ================================================================================

def main():
    """
    Main function - routes to interactive or single prediction mode.
    
    This function:
    1. Loads the trained model
    2. Checks command-line arguments
    3. Routes to appropriate prediction mode
    """
    
    print("="*80)
    print("CANCER TYPE PREDICTOR")
    print("="*80)
    
    # Load model
    model_data = load_model()
    
    # --- Check command-line arguments ---
    if len(sys.argv) < 2:
        # Interactive mode - no arguments
        interactive_mode(model_data)
    
    elif len(sys.argv) == 3:
        # Single prediction mode - two arguments
        avg_meth = sys.argv[1]
        tissue = sys.argv[2]
        single_prediction_mode(avg_meth, tissue, model_data)
    
    else:
        # Invalid arguments
        print("\n[USAGE]")
        print("  Interactive mode: python predict_cancer_type.py")
        print("  Single prediction: python predict_cancer_type.py <methylation> <tissue_type>")
        print("\n[EXAMPLES]")
        print("  python predict_cancer_type.py 0.35 tumor")
        print("  python predict_cancer_type.py 0.65 normal\n")
        sys.exit(1)


if __name__ == '__main__':
    main()
