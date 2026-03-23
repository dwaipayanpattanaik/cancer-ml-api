"""Unit tests for sample lookup and feature extraction.

Tests:
- CSV lookup
- Excel lookup
- Missing sample
- Feature extraction with variant column names
"""

import pandas as pd
import pytest
from pathlib import Path

import predict_by_sample_id as pbs


def test_find_sample_in_csv(tmp_path, monkeypatch):
    df = pd.DataFrame({'Sample_ID': ['S1'], 'Avg_Methylation': [0.5], 'Tissue_Type': ['Tumor']})
    (tmp_path / 'master.csv').write_text(df.to_csv(index=False))
    monkeypatch.setattr(pbs, 'DATA_DIR', tmp_path)

    path, row = pbs.find_sample_in_data('S1')
    assert path is not None and path.name == 'master.csv'
    assert row['Sample_ID'] == 'S1'


def test_find_sample_in_excel_correct(tmp_path, monkeypatch):
    df = pd.DataFrame({'Sample-ID': ['LUAD-1'], 'Avg_Methylation': [0.33], 'Tissue_Type': ['Tumor']})
    excel_path = tmp_path / 'luad.xlsx'
    df.to_excel(excel_path, index=False)
    monkeypatch.setattr(pbs, 'DATA_DIR', tmp_path)

    path, row = pbs.find_sample_in_data('LUAD-1')
    assert path is not None and path.name == 'luad.xlsx'
    assert str(row['Sample-ID']) == 'LUAD-1'


def test_find_missing_sample(tmp_path, monkeypatch):
    df = pd.DataFrame({'Sample_ID': ['S1']})
    (tmp_path / 'master.csv').write_text(df.to_csv(index=False))
    monkeypatch.setattr(pbs, 'DATA_DIR', tmp_path)

    path, row = pbs.find_sample_in_data('NOTFOUND')
    assert path is None and row is None


def test_extract_features_variants():
    s = pd.Series({'Sample-ID': 'S2', 'avg_methylation': 0.45, 'sample_type': 'Tumor', 'stage': 'Stage I', 'Age': 55, 'Smoking_Status': 'Never'})
    f = pbs.extract_features_from_row(s)
    assert f['sample_id'] == 'S2'
    assert abs(float(f['avg_beta']) - 0.45) < 1e-6
    assert f['tissue_type'] == 'Tumor'
    assert f['stage_group'] == 'Stage I'
    assert f['age'] == 55
    assert f['smoking_status'] == 'Never'
