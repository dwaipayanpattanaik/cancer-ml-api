"""
Machine Learning Models Module
==============================
Implements two Layer B models for TCGA cancer methylation analysis:

1. Model 1 - Tumor vs Normal Classifier
   Input: Average DNA methylation (avg_beta) + cancer type
   Output: Probability that tissue is tumor-like (0-1)
   Use case: Early tissue sample classification

2. Model 2 - High-Risk Hypomethylation Detector
   Input: Stage group, age, smoking status (NOT methylation to avoid label leakage)
   Output: Probability that a tumor is in low-methylation, high-risk state
   Use case: Identify tumors with reduced transposable-element control
   Label: Bottom 25% of tumor methylation = "high-risk"
"""

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, classification_report

def train_tumor_vs_normal(df, out_path=None):
    """
    Train Model 1: Tumor vs Normal tissue classifier.
    
    This model learns to distinguish tumor tissue from normal tissue based on
    methylation patterns. It uses logistic regression with optional categorical
    features (cancer type).
    
    Pipeline:
    1. Drop rows with missing avg_beta
    2. Features: avg_beta (scaled) + cancer_type (one-hot encoded)
    3. Target: 1 if Tumor, 0 if Normal
    4. Train/test split: 80/20 stratified
    5. Train logistic regression
    6. Report AUC and classification metrics
    
    Args:
        df (pd.DataFrame): Sample table from build_sample_table()
                          Must contain: avg_beta, sample_type
                          Optional: cancer_type
        out_path (str or Path, optional): Path to save trained model pickle
    
    Returns:
        sklearn Pipeline: Trained model with preprocessing + classifier
                         Use model.predict_proba(X) for probabilities
    
    Example:
        >>> model = train_tumor_vs_normal(samples, out_path='models/tumor_vs_normal.joblib')
        >>> prob = model.predict_proba([{'avg_beta': 0.45, 'cancer_type': 'BRCA'}])
    """
    # Clean data: remove rows with missing methylation; df is pandas dataframe
    df = df.copy().dropna(subset=['avg_beta']) #copy makes a duplicate so I don't ruin the original data; dropna -> if a row is missing the DNA data (avg_beta), delete that row.
    if df.empty:
        print("No samples with avg_beta found for tumor vs normal training.")
        return None
    
    # Prepare features: always include avg_beta, optionally cancer_type
    X = df[['avg_beta']].copy()
    if 'cancer_type' in df.columns:
        X = pd.concat([X, df['cancer_type']], axis=1)
    
    # Prepare target: 1 = Tumor, 0 = Normal
    y = (df['sample_type'] == 'Tumor').astype(int)
    
    # Define preprocessing pipeline
    # Separate categorical and numerical columns
    cat_cols = X.select_dtypes(include=['object','category']).columns.tolist() 
    num_cols = X.select_dtypes(include=[np.number]).columns.tolist()
    
    # Transform: scale numbers, one-hot encode categories
    pre = ColumnTransformer([
        ('num', StandardScaler(), num_cols), # puts the numbers on a comparable scale for logistic regression
        ('cat', OneHotEncoder(handle_unknown='ignore'), cat_cols) # cat is cancer type; One Hot Ecoder will assign each sample a 1 if it is lung, breast, or colon cancer, and it will assign a 0 to the other types
    ])
    
    # Full pipeline: preprocessing + logistic regression
    pipe = Pipeline([
        ('pre', pre),
        ('clf', LogisticRegression(max_iter=1000))
    ])
    
    # Split into train/test (80/20, stratified by class)
    X_train, X_test, y_train, y_test = train_test_split( # X is the feature variables (independent variables), and y is the target variables (dependent variables)
        X, y, stratify=y, test_size=0.2, random_state=42 #stratify ensures there is no class imbalance between samples of lung, breast, and colon cancer
    ) # random_state = 42 is just a common convention to ensure reproducibility; it ensures that the same random split will occur each time the code is run, which is important for consistent results and debugging.
    
    # Train model
    pipe.fit(X_train, y_train)
    
    # Evaluate: get probability predictions for test set
    preds = pipe.predict_proba(X_test)[:,1]  # probability of being tumor (class 1)
    auc = roc_auc_score(y_test, preds)
    print('Tumor vs Normal AUC:', auc)
    print(classification_report(y_test, pipe.predict(X_test)))
    
    # Save model if path provided
    if out_path:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(pipe, out_path)
    
    return pipe

def train_hypomethylation_model(df, metadata_features, out_path=None):
    """
    Train Model 2: High-Risk Hypomethylation detector.
    
    This model predicts which tumors are in a dangerous low-methylation state.
    Low methylation may indicate reduced control of transposable elements.
    
    Key constraint: Does NOT use methylation as input to avoid label leakage
    (the target is defined by methylation, so using it as input would cheat).
    
    Label definition (on tumor samples only):
    - High-risk: avg_beta <= 25th percentile (lowest methylation tumors)
    - Low-risk: avg_beta > 25th percentile
    
    Pipeline:
    1. Filter to tumor samples only
    2. Compute 25th percentile of avg_beta (threshold)
    3. Label bottom 25% as high-risk
    4. Features: stage_group, cancer_type, age, etc. (NO methylation)
    5. Train logistic regression
    6. Report AUC and metrics
    
    Args:
        df (pd.DataFrame): Sample table from build_sample_table()
                          Must contain: sample_type, avg_beta
        metadata_features (list): Feature column names to use as input
                                 Examples: ['stage_group', 'age', 'smoking_status']
                                 MUST NOT include 'avg_beta'
        out_path (str or Path, optional): Path to save trained model + threshold
    
    Returns:
        tuple: (sklearn Pipeline, float threshold)
               - Pipeline: trained classifier for new tumor predictions
               - threshold: 25th percentile avg_beta value used for labeling
                           (for reference when applying model to new data)
    
    Example:
        >>> model, q25 = train_hypomethylation_model(
        ...     samples, 
        ...     metadata_features=['stage_group', 'age'],
        ...     out_path='models/hypomethylation.joblib'
        ... )
        >>> print(f'High-risk threshold (25th percentile): {q25}')
    """
    # Filter to tumor samples only
    df_tumor = df[df['sample_type']=='Tumor'].copy().dropna(subset=['avg_beta']) # drop any rows with average methylation
    if df_tumor.empty:
        print("No tumor samples with avg_beta found for hypomethylation model.")
        return None, None
    
    # Compute 25th percentile of methylation on tumors
    # Tumors below this threshold are labeled "high-risk"
    q25 = df_tumor['avg_beta'].quantile(0.25)
    
    # Create binary label: 1 = high-risk (low methylation), 0 = low-risk (normal methylation)
    df_tumor = df_tumor.copy()
    df_tumor['high_risk'] = (df_tumor['avg_beta'] <= q25).astype(int)
    
    # Prepare features (explicitly exclude methylation to avoid leakage)
    X = df_tumor[metadata_features].copy()
    y = df_tumor['high_risk']
    
    # Handle missing values: fill with 'missing' placeholder
    X = X.fillna('missing')
    
    # Define preprocessing pipeline
    cat_cols = X.select_dtypes(include=['object','category']).columns.tolist()
    num_cols = X.select_dtypes(include=[np.number]).columns.tolist()
    
    pre = ColumnTransformer([
        ('num', StandardScaler(), num_cols),
        ('cat', OneHotEncoder(handle_unknown='ignore'), cat_cols)
    ])
    
    # Full pipeline: preprocessing + logistic regression
    pipe = Pipeline([
        ('pre', pre),
        ('clf', LogisticRegression(max_iter=1000))
    ])
    
    # Train/test split (stratified)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, stratify=y, test_size=0.2, random_state=42
    )
    
    # Train model
    pipe.fit(X_train, y_train)
    
    # Evaluate
    preds = pipe.predict_proba(X_test)[:,1]  # probability of being high-risk
    auc = roc_auc_score(y_test, preds)
    print('Hypomethylation proxy AUC:', auc)
    print(classification_report(y_test, pipe.predict(X_test)))
    
    # Save model + threshold
    if out_path:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({'pipeline': pipe, 'q25': q25}, out_path)
    
    return pipe, q25