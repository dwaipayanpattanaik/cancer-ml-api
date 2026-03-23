"""
Synthetic Data Generator
========================
Creates realistic synthetic TCGA methylation data for development, testing, and debugging.

Generates:
- Methylation files: Two-column format (CpG_ID, beta_value)
- Metadata CSV/XLSX: Sample info with cancer type, stage, demographics

Usage:
    python src/generate_synthetic_data.py
    
This creates:
- data/methylation/*.txt (1000 CpG sites per sample)
- data/metadata.xlsx
- data/metadata.csv
"""

import random
from pathlib import Path
import numpy as np
import pandas as pd

def make_barcode(sample_type='01'):
    """
    Generate a synthetic TCGA-style barcode.
    
    Format: TCGA-XX-YYYY-ZZA
    where XX=center code, YYYY=patient ID, ZZ=sample type (01=tumor, 11=normal), A=batch
    
    Args:
        sample_type (str): '01' for tumor, '11' for normal
    
    Returns:
        str: TCGA barcode, e.g., 'TCGA-AB-1234-01A'
    """
    tcga = "TCGA"
    center = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=2))
    patient = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=4))
    suffix = sample_type + random.choice(['A','B','C'])
    return f"{tcga}-{center}-{patient}-{suffix}" # basic concatenation of strings

def write_methylation_file(path, n_cpg=1000, beta_dist='beta', mean=0.5, std=0.1):
    """
    Write a synthetic methylation file.
    
    Format: Two-column text file
    Column 1: CpG site ID (cg000000, cg000001, ...)
    Column 2: Beta value (methylation level, 0-1)
    
    Args:
        path (str or Path): Output file path
        n_cpg (int): Number of CpG sites to generate
        beta_dist (str): 'beta' (bounded) or 'normal' (unbounded, clipped)
        mean (float): Mean methylation level (0-1)
        std (float): Standard deviation
    
    Returns:
        None (writes file to disk)
    """
    # Generate beta values using appropriate distribution
    if beta_dist == 'beta':
        # Beta distribution: naturally bounded [0,1]
        # Alpha, Beta params tuned by mean and variance
        a, b = mean*5+0.1, (1-mean)*5+0.1
        betas = np.random.beta(a, b, size=n_cpg)
    else:
        # Normal distribution: clip to [0,1]
        betas = np.clip(np.random.normal(mean, std, size=n_cpg), 0, 1)
    
    # Write to file: CpG_ID <tab> beta_value
    with open(path, 'w', encoding='utf-8') as f:
        for i, b in enumerate(betas):
            f.write(f"cg{i:06d}\t{b:.5f}\n")

def generate_dataset(out_dir="data/methylation", meta_path="data/metadata.xlsx",
                     n_tumor=60, n_normal=40, n_cpg=1000):
    """
    Generate a complete synthetic methylation dataset.
    
    Creates:
    1. n_tumor tumor sample files (low to moderate methylation)
    2. n_normal normal sample files (high methylation)
    3. Metadata CSV/XLSX with sample info
    
    Tumor methylation distribution:
    - 70% moderate (mean=0.5)
    - 30% low/hypomethylated (mean=0.3) to simulate high-risk tumors
    
    Normal methylation distribution:
    - High (mean=0.6) to simulate protective methylation
    
    Args:
        out_dir (str): Directory to write methylation files
        meta_path (str): Path to save metadata XLSX
        n_tumor (int): Number of tumor samples
        n_normal (int): Number of normal samples
        n_cpg (int): Number of CpG sites per sample
    
    Returns:
        None (writes files to disk)
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    rows = []
    cancer_types = ['BRCA', 'COAD', 'LUAD']  # Breast, Colon, Lung
    
    # Generate normal samples (higher methylation, protective)
    print(f"Generating {n_normal} normal samples...")
    for i in range(n_normal):
        barcode = make_barcode('11')  # 11 = normal
        fname = f"{barcode}.txt"
        path = out_dir / fname
        # Normals: higher methylation (mean=0.6)
        write_methylation_file(path, n_cpg=n_cpg, beta_dist='beta', mean=0.6)
        rows.append({
            'file': fname,
            'barcode': barcode,
            'cancer_type': random.choice(cancer_types),
            'tumor_stage': 'Normal',
            'age': random.randint(40, 80),
            'smoking_status': random.choice(['never', 'former', 'current'])
        })
    
    # Generate tumor samples (varied methylation)
    print(f"Generating {n_tumor} tumor samples...")
    for i in range(n_tumor):
        barcode = make_barcode('01')  # 01 = tumor
        fname = f"{barcode}.txt"
        path = out_dir / fname
        
        # Mix: 70% moderate methylation, 30% low methylation (hypomethylated)
        # Hypomethylated tumors simulate high-risk, transposable-element active state
        if random.random() < 0.3:
            mean = 0.3  # Low methylation (hypomethylated, high-risk)
        else:
            mean = 0.5  # Moderate methylation
        
        write_methylation_file(path, n_cpg=n_cpg, beta_dist='beta', mean=mean)
        rows.append({
            'file': fname,
            'barcode': barcode,
            'cancer_type': random.choice(cancer_types),
            'tumor_stage': random.choice(['I', 'II', 'III', 'IV']),
            'age': random.randint(35, 85),
            'smoking_status': random.choice(['never', 'former', 'current'])
        })
    
    # Create metadata DataFrame
    meta = pd.DataFrame(rows)
    meta = meta[['barcode', 'file', 'cancer_type', 'tumor_stage', 'age', 'smoking_status']]
    
    # Add File_ID, Sample_ID, sample_type, avg_beta, stage_group for compatibility
    meta['File_ID'] = meta['file'].str.replace('.txt', '')
    meta['Sample_ID'] = meta['barcode']
    # Determine sample_type from barcode
    meta['sample_type'] = meta['barcode'].apply(lambda x: 'Normal' if '-11' in x else 'Tumor')
    # Map tumor_stage to stage_group
    meta['stage_group'] = meta['tumor_stage'].apply(
        lambda x: 'Early' if x in ['I', 'IA', 'IB', 'II', 'IIA', 'IIB'] else ('Late' if x in ['III', 'IIIA', 'IIIB', 'IIIC', 'IV'] else None)
    )
    # Tissue_Type column for legacy support
    meta['Tissue_Type'] = meta['sample_type']
    
    # Compute avg_beta from the generated methylation files
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from data_processing import compute_avg_beta_from_file
    avg_betas = []
    for fname in meta['file']:
        fpath = out_dir / fname
        avg = compute_avg_beta_from_file(fpath)
        avg_betas.append(avg)
    meta['Avg_Methylation'] = avg_betas
    meta['avg_beta'] = avg_betas
    
    # Write both XLSX and CSV for compatibility
    meta_parent = Path(meta_path).parent
    meta_parent.mkdir(parents=True, exist_ok=True)
    meta.to_excel(meta_path, index=False)
    
    # Also write CSV for cross-platform compatibility
    csv_path = Path(meta_path).with_suffix('.csv')
    meta.to_csv(csv_path, index=False)
    
    print(f"Generated {len(rows)} methylation files in {out_dir}")
    print(f"Metadata saved to {meta_path} and {csv_path}")

if __name__ == "__main__":
    # Generate synthetic dataset with defaults
    generate_dataset()