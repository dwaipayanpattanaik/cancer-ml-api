"""
Data Processing Module
======================
Loads methylation data and metadata, merges them, and prepares samples for model training.

Key Functions:
- build_sample_table(): Main entry point; loads metadata and optionally reads methylation files
- compute_avg_beta_from_file(): Reads a methylation file and computes average beta value
- sample_type_from_barcode(): Extracts Tumor/Normal label from TCGA barcode (deprecated with File_ID)
"""

import re
from pathlib import Path
import pandas as pd

def _extract_barcode_from_name(name):
    """
    Extract TCGA barcode from filename using regex pattern.
    Example: "TCGA-BH-A18H-01A.txt" -> "TCGA-BH-A18H-01A"
    
    Args:
        name (str): Filename to search
    
    Returns:
        str or None: TCGA barcode if found, else None
    """
    m = re.search(r'TCGA-[A-Z0-9]{2}-[A-Z0-9]{4}-[0-9]{2}[A-Z]?', name, re.IGNORECASE)
    return m.group(0) if m else None

def sample_type_from_barcode(barcode):
    """
    Determine sample type (Tumor/Normal) from TCGA barcode.
    TCGA barcode format: TCGA-XX-YYYY-ZZA
    where ZZ (first 2 chars of 4th segment):
    - 01 = Primary Tumor
    - 11 = Solid Normal
    
    Args:
        barcode (str): TCGA barcode
    
    Returns:
        str: 'Tumor', 'Normal', 'Other', or 'Unknown'
    """
    if not isinstance(barcode, str):
        return 'Unknown'
    parts = barcode.split('-')
    if len(parts) < 4:
        return 'Unknown'
    code = parts[3][:2]
    if code == '01':
        return 'Tumor'
    if code == '11':
        return 'Normal'
    return 'Other'

def compute_avg_beta_from_file(path):
    """
    Read a methylation file and compute the average beta (methylation) value.
    
    Methylation file format (tab or comma separated):
    Column 1: CpG site ID (e.g., cg000001)
    Column 2: Beta value (float between 0 and 1)
    
    Args:
        path (str or Path): Path to methylation file
    
    Returns:
        float: Average beta value (NaN if file is empty or invalid)
    """
    path = Path(path)
    df = None
    # Try multiple separators to be flexible with file formats
    for sep in ['\t', ',', r'\s+']:
        try:
            df = pd.read_csv(path, sep=sep, header=None, usecols=[1], names=['beta'], engine='python')
            break
        except Exception:
            df = None
    if df is None:
        # Last attempt: whitespace-delimited
        df = pd.read_csv(path, header=None, engine='python', delim_whitespace=True, usecols=[1], names=['beta'])
    # Convert to numeric, ignoring missing values
    df['beta'] = pd.to_numeric(df['beta'], errors='coerce')
    return df['beta'].mean(skipna=True)

def build_sample_table(meth_dir=None, metadata_path=None, file_to_barcode=None):
    """
    Load sample data from metadata and optionally compute methylation averages from files.
    
    Priority:
    1. If metadata_path exists, load it (primary source of truth)
    2. Rename columns: Tissue_Type -> sample_type, Avg_Methylation -> avg_beta
    3. If meth_dir exists, compute avg_beta from files and merge with metadata
    
    Args:
        meth_dir (str or Path, optional): Directory containing methylation files
        metadata_path (str or Path, optional): Path to metadata CSV/XLSX
        file_to_barcode (dict, optional): Mapping of filenames to barcodes (deprecated)
    
    Returns:
        pd.DataFrame: Sample table with columns:
            - File_ID: Unique sample identifier (UUID)
            - Sample_ID: TCGA sample barcode (if available)
            - sample_type: 'Tumor' or 'Normal'
            - avg_beta: Average methylation (0-1)
            
            - stage_group: 'Early' or 'Late' (if available)
            - (and other metadata columns)
    """
    # If metadata_path exists, load it first (it's the main source of truth)
    samples = None
    if metadata_path:
        if str(metadata_path).lower().endswith(('.xlsx', '.xls')):
            samples = pd.read_excel(metadata_path, engine='openpyxl')
        else:
            samples = pd.read_csv(metadata_path)
        # Rename Tissue_Type to sample_type if present
        if 'Tissue_Type' in samples.columns:
            samples['sample_type'] = samples['Tissue_Type']
        # Rename Avg_Methylation to avg_beta if present
        if 'Avg_Methylation' in samples.columns:
            samples['avg_beta'] = samples['Avg_Methylation']
        # If sample_type not yet available, try to infer from barcode if Sample_ID exists
        if 'sample_type' not in samples.columns and 'Sample_ID' in samples.columns:
            samples['sample_type'] = samples['Sample_ID'].apply(sample_type_from_barcode)
    else:
        samples = pd.DataFrame()
    
    # If methylation directory provided, compute averages from files
    if meth_dir:
        meth_dir = Path(meth_dir)
        rows = []
        if meth_dir.exists():
            for p in meth_dir.glob('*'):
                if p.is_file():
                    avg = compute_avg_beta_from_file(p)
                    file_id = p.stem  # use filename without extension as File_ID
                    rows.append({'File_ID': file_id, 'file': p.name, 'path': str(p), 'avg_beta': avg})
            if rows:
                file_samples = pd.DataFrame(rows)
                if samples.empty:
                    samples = file_samples
                else:
                    # merge on File_ID if both exist
                    if 'File_ID' in samples.columns:
                        # Use suffixes to handle column collisions
                        samples = samples.merge(
                            file_samples[['File_ID', 'avg_beta']], 
                            on='File_ID', 
                            how='left',
                            suffixes=('_metadata', '_file')
                        )
                        # If file-computed avg_beta exists and metadata avg_beta is missing, use file version
                        if 'avg_beta_file' in samples.columns:
                            if 'avg_beta_metadata' in samples.columns:
                                # Prefer file-computed if metadata version is NaN
                                samples['avg_beta'] = samples['avg_beta_metadata'].fillna(samples['avg_beta_file'])
                                samples = samples.drop(columns=['avg_beta_metadata', 'avg_beta_file'])
                            else:
                                samples = samples.rename(columns={'avg_beta_file': 'avg_beta'})
    
    return samples