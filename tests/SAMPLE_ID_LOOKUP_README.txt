SAMPLE ID LOOKUP & PREDICTION SYSTEM
====================================

FEATURE:
========
Given a sample ID, the system:
1. Searches through all CSV files
2. Finds the sample
3. Extracts all features
4. Runs all three models
5. Returns comprehensive predictions

USAGE:
======
python predict_by_sample_id.py <SAMPLE_ID>

Examples:
  python predict_by_sample_id.py TCGA-BH-A18H-01A
  python predict_by_sample_id.py TCGA-AA-3872-01A
  python predict_by_sample_id.py TCGA-B7-E938-11B


CSV FILES SEARCHED:
===================
1. data/Master Table_DNA Methylation - Sheet1.csv (BRCA)
   - Column: Sample-ID
   
2. data/COAD_Master Table_FINAL.csv (COAD)
   - Column: Sample_ID
   - Note: First row is skipped (title row)
   
3. data/metadata_LUAD.csv (LUAD)
   - Column: Sample_ID


FEATURES EXTRACTED:
===================
From Sample Row:
  - Sample ID
  - Cancer Type (BRCA, COAD, LUAD)
  - Tissue Type (Normal or Tumor)
  - Avg Methylation (0.0-1.0)
  - Stage Group
  - Age
  - Smoking Status
  - Stage Clean


MODELS RUN:
===========

MODEL 1: Tumor vs Normal Classifier
  Input: avg_methylation + cancer_type
  Output:
    - Classification: NORMAL or TUMOR
    - P(Normal): Probability of normal
    - P(Tumor): Probability of tumor
    - Confidence: How sure the model is

MODEL 2: High-Risk Hypomethylation Detector
  Input: stage_group + age + smoking_status
  Output:
    - Classification: NORMAL-RISK or HIGH-RISK
    - P(Normal Risk): Low risk probability
    - P(High Risk): High risk probability
    - Confidence: Model confidence
  Note: Only works if demographic data available

CANCER TYPE CLASSIFIER
  Input: avg_methylation + tissue_type
  Output:
    - Predicted Cancer Type: BRCA, COAD, or LUAD
    - P(BRCA), P(COAD), P(LUAD): Probabilities
    - Confidence: How sure about cancer type


EXAMPLE OUTPUT:
===============

Sample: TCGA-AA-3872-01A (COAD)
-----------
SAMPLE DATA:
  Cancer Type: COAD
  Tissue Type: tumor
  Avg Methylation: 0.2137
  Stage: Early

MODEL 1: Tumor vs Normal
  Classification: TUMOR
  P(Normal): 0.0761 (7.6%)
  P(Tumor): 0.9239 (92.4%)
  Confidence: 0.9239

MODEL 2: High-Risk Detector
  Warning: Missing features (age, smoking status)

CANCER TYPE CLASSIFIER:
  Predicted: COAD
  P(BRCA): 0.1138 (11.4%)
  P(COAD): 0.8856 (88.6%)
  P(LUAD): 0.0005 (0.05%)
  Confidence: 0.8856


WORKFLOW:
=========

1. User provides Sample ID
   ↓
2. System searches CSV files
   ↓
3. Sample found → Extract features
   ↓
4. Run Model 1 → Get tumor/normal prediction
   ↓
5. Run Model 2 → Get risk stratification (if data available)
   ↓
6. Run Cancer Type Classifier → Confirm cancer type
   ↓
7. Return all predictions with confidence scores


ADVANTAGES:
===========
✓ No manual data entry
✓ Automatic feature extraction
✓ Uses actual patient data from CSV
✓ Runs all models in one command
✓ Provides confidence scores
✓ Fast lookup and prediction
✓ Works with any sample in the datasets


LIMITATIONS:
============
- Model 2 requires demographic data (age, smoking status)
- Sample must exist in one of the three CSV files
- Case-sensitive sample ID matching
- Some CSV columns optional (shows warnings if missing)


TROUBLESHOOTING:
================

Error: "Sample not found in any CSV file"
  → Check sample ID spelling
  → Sample may not be in dataset
  → Verify CSV files are in data/ folder

Error: "Model not found"
  → Run training scripts first:
    python train_cancer_models_simple.py
    python train_cancer_type_classifier.py

Warning: "Missing features for Model 2"
  → Demographic data not in CSV
  → Model 2 cannot predict
  → Model 1 still works


FUTURE ENHANCEMENTS:
====================
1. Add database lookup (instead of CSV files)
2. Add batch prediction (multiple sample IDs)
3. Add export to CSV/JSON
4. Add confidence threshold filtering
5. Add cross-validation on predictions
6. Add feature importance visualization
