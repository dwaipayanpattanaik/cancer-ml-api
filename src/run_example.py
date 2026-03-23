"""
Example Pipeline: Train Both Models
====================================
Main entry point to run the full methylation analysis pipeline:
1. Load metadata + methylation data
2. Train Model 1 (Tumor vs Normal)
3. Train Model 2 (High-Risk Hypomethylation)

Usage:
    python -m src.run_example
"""

from .data_processing import build_sample_table
from .models import train_tumor_vs_normal, train_hypomethylation_model
from pathlib import Path

def main():
    """
    Main pipeline execution.
    
    Steps:
    1. Locate metadata file (prefer XLSX, fallback to CSV)
    2. Load samples from metadata and methylation directory
    3. Display sample summary
    4. Train Model 1 (Tumor vs Normal) and save
    5. Train Model 2 (Hypomethylation Proxy) and save
    
    Outputs:
    - models/tumor_vs_normal.joblib: Trained Model 1 pipeline
    - models/hypomethylation.joblib: Trained Model 2 + threshold
    """
    
    # Locate metadata file (prefer xlsx, fallback to csv)
    meta_xlsx = Path('data/metadata.xlsx')
    meta_csv = Path('data/metadata.csv')
    meta_path = meta_xlsx if meta_xlsx.exists() else (meta_csv if meta_csv.exists() else None)
    
    # Load samples from metadata (methylation dir optional if Avg_Methylation already in metadata)
    data_dir = Path('data/methylation')
    samples = build_sample_table(
        meth_dir=data_dir if data_dir.exists() else None, 
        metadata_path=meta_path
    )

    # Display summary statistics
    print('Samples loaded:', len(samples))
    if not samples.empty:
        # Show relevant columns if they exist
        cols_to_show = [c for c in ['File_ID', 'Sample_ID', 'sample_type', 'avg_beta', 'stage_group'] 
                        if c in samples.columns]
        print(samples[cols_to_show].head())

    # Train Model 1: Tumor vs Normal Classifier
    print("\n=== Training Model 1: Tumor vs Normal ===")
    _ = train_tumor_vs_normal(samples, out_path='models/tumor_vs_normal.joblib')

    # Train Model 2: High-Risk Hypomethylation Detector
    # Select available metadata features (avoid methylation to prevent label leakage)
    print("\n=== Training Model 2: High-Risk Hypomethylation ===")
    metadata_features = [c for c in ['stage_group', 'stage_clean', 'stage', 'cancer_type', 
                                      'tumor_stage', 'age', 'smoking_status'] 
                         if c in samples.columns]
    if metadata_features:
        _ = train_hypomethylation_model(samples, metadata_features, 
                                       out_path='models/hypomethylation.joblib')
    else:
        print('No metadata features found for hypomethylation model. ' + 
              'Add columns like stage_group, cancer_type, age to data/metadata.csv')

if __name__ == '__main__':
    main()