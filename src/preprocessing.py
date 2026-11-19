"""
Preprocessing and Feature Engineering pipeline module.
Handles cleaning, categorization, encoding, scaling, and train/test splitting.
Provides explicit management of period grade data leakage (G1, G2).
"""

import os
import sys
import pandas as pd
import numpy as np

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from typing import Tuple, Dict, Any, Optional, List
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

LABEL_MAPPING = {
    "faible": 0,
    "moyen": 1,
    "élevé": 2
}

INV_LABEL_MAPPING = {v: k for k, v in LABEL_MAPPING.items()}

BINARY_COLUMNS = [
    "school", "sex", "address", "famsize", "Pstatus",
    "schoolsup", "famsup", "paid", "activities", "nursery",
    "higher", "internet", "romantic"
]

NOMINAL_COLUMNS = ["Mjob", "Fjob", "reason", "guardian"]

NUMERICAL_SCALE_COLUMNS = ["age", "absences"]

ORDINAL_COLUMNS = [
    "Medu", "Fedu", "traveltime", "studytime", "failures",
    "famrel", "freetime", "goout", "Dalc", "Walc", "health"
]

PERIOD_GRADES = ["G1", "G2"]

def categorize_grade(
    grade: float,
    low_cutoff: float = 10.0,
    high_cutoff: float = 14.0
) -> str:
    """
    Discretize a numeric grade (0-20) into 3 academic performance levels.
    
    Academic Rationale (Moroccan/French Academic Grading Scale - EMSI):
        - < 10.0: 'faible' (Non validé / Insuffisant - Module failed)
        - 10.0 <= grade < 14.0: 'moyen' (Passable / Assez bien - Standard pass)
        - >= 14.0: 'élevé' (Bien / Très bien - Academic excellence)
    """
    if grade < low_cutoff:
        return "faible"
    elif grade < high_cutoff:
        return "moyen"
    else:
        return "élevé"

def encode_binary_features(df: pd.DataFrame) -> pd.DataFrame:
    """Encode binary categorical features into 0 and 1."""
    df_enc = df.copy()
    
    binary_maps = {
        "school": {"GP": 0, "MS": 1},
        "sex": {"F": 0, "M": 1},
        "address": {"R": 0, "U": 1},
        "famsize": {"LE3": 0, "GT3": 1},
        "Pstatus": {"A": 0, "T": 1},
        "schoolsup": {"no": 0, "yes": 1},
        "famsup": {"no": 0, "yes": 1},
        "paid": {"no": 0, "yes": 1},
        "activities": {"no": 0, "yes": 1},
        "nursery": {"no": 0, "yes": 1},
        "higher": {"no": 0, "yes": 1},
        "internet": {"no": 0, "yes": 1},
        "romantic": {"no": 0, "yes": 1},
    }
    
    for col, mapping in binary_maps.items():
        if col in df_enc.columns:
            df_enc[col] = df_enc[col].map(mapping)
            
    return df_enc

def encode_nominal_features(df: pd.DataFrame, nominal_cols: Optional[List[str]] = None) -> pd.DataFrame:
    """One-hot encode nominal variables with drop_first=True to avoid multicollinearity."""
    cols = nominal_cols or NOMINAL_COLUMNS
    existing_cols = [c for c in cols if c in df.columns]
    df_enc = pd.get_dummies(df, columns=existing_cols, drop_first=True, dtype=int)
    return df_enc

def build_cleaned_dataset(
    df_raw: pd.DataFrame,
    low_cutoff: float = 10.0,
    high_cutoff: float = 14.0
) -> pd.DataFrame:
    """
    Clean dataset and add target columns (text and encoded integer).
    Removes exact duplicates if present and handles missing values.
    """
    df = df_raw.copy()
    
    # 1. Drop duplicates if any
    df = df.drop_duplicates().reset_index(drop=True)
    
    # 2. Add target classes
    df["target"] = df["G3"].apply(lambda g: categorize_grade(g, low_cutoff, high_cutoff))
    df["target_encoded"] = df["target"].map(LABEL_MAPPING)
    
    return df

def prepare_features(
    df_cleaned: pd.DataFrame,
    include_period_grades: bool = False,
    scale_numerical: bool = True
) -> Tuple[pd.DataFrame, pd.Series, Optional[StandardScaler]]:
    """
    Transform cleaned dataset into feature matrix X and target vector y.
    
    Args:
        df_cleaned: Cleaned DataFrame with 'target_encoded' and 'G3'.
        include_period_grades: If False (recommended for early semester risk detection),
                               G1 and G2 are excluded to eliminate data leakage.
        scale_numerical: Whether to apply StandardScaler to continuous features (age, absences).
        
    Returns:
        (X, y, scaler) tuple
    """
    df = df_cleaned.copy()
    y = df["target_encoded"]
    
    # Drop target columns and final raw grade G3 from features
    cols_to_drop = ["G3", "target", "target_encoded"]
    if not include_period_grades:
        cols_to_drop.extend(PERIOD_GRADES)
        
    df_features = df.drop(columns=[c for c in cols_to_drop if c in df.columns])
    
    # Encode binary columns
    df_features = encode_binary_features(df_features)
    
    # One-hot encode nominal columns
    df_features = encode_nominal_features(df_features)
    
    # Scale continuous variables if requested
    scaler = None
    if scale_numerical:
        scaler = StandardScaler()
        scale_cols = [c for c in NUMERICAL_SCALE_COLUMNS if c in df_features.columns]
        if include_period_grades:
            # Also scale G1 and G2 if included
            scale_cols.extend([c for c in PERIOD_GRADES if c in df_features.columns])
        df_features[scale_cols] = scaler.fit_transform(df_features[scale_cols])
        
    return df_features, y, scaler

def split_and_save_data(
    subject: str = "mat",
    test_size: float = 0.2,
    random_state: int = 42,
    output_dir: Optional[str] = None
) -> Dict[str, str]:
    """
    Complete pipeline: loads raw data, creates cleaned and preprocessed versions,
    splits into train/test with stratification, and saves artifacts to disk.
    
    Generates:
        - student_cleaned.csv (human readable cleaned dataset with target classes)
        - student_encoded_full.csv (with G1/G2 period grades)
        - student_encoded_early.csv (without G1/G2 - no data leakage)
        - X_train, X_test, y_train, y_test for both scenarios
    """
    from src.data_loader import load_raw_dataset
    
    out_dir = output_dir or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "processed"))
    os.makedirs(out_dir, exist_ok=True)
    
    df_raw = load_raw_dataset(subject)
    df_cleaned = build_cleaned_dataset(df_raw)
    
    cleaned_path = os.path.join(out_dir, f"student_{subject}_cleaned.csv")
    df_cleaned.to_csv(cleaned_path, index=False)
    
    saved_files = {"cleaned": cleaned_path}
    
    # Scenario A: Early detection (WITHOUT G1, G2)
    X_early, y_early, _ = prepare_features(df_cleaned, include_period_grades=False, scale_numerical=False)
    X_tr_e, X_te_e, y_tr_e, y_te_e = train_test_split(
        X_early, y_early, test_size=test_size, random_state=random_state, stratify=y_early
    )
    
    p_early = os.path.join(out_dir, f"student_{subject}_early_features.csv")
    X_early.assign(target=y_early).to_csv(p_early, index=False)
    saved_files["early_dataset"] = p_early
    
    p_tr_e = os.path.join(out_dir, f"train_{subject}_early.csv")
    p_te_e = os.path.join(out_dir, f"test_{subject}_early.csv")
    X_tr_e.assign(target=y_tr_e).to_csv(p_tr_e, index=False)
    X_te_e.assign(target=y_te_e).to_csv(p_te_e, index=False)
    saved_files["train_early"] = p_tr_e
    saved_files["test_early"] = p_te_e
    
    # Scenario B: Full features (WITH G1, G2)
    X_full, y_full, _ = prepare_features(df_cleaned, include_period_grades=True, scale_numerical=False)
    X_tr_f, X_te_f, y_tr_f, y_te_f = train_test_split(
        X_full, y_full, test_size=test_size, random_state=random_state, stratify=y_full
    )
    
    p_full = os.path.join(out_dir, f"student_{subject}_full_features.csv")
    X_full.assign(target=y_full).to_csv(p_full, index=False)
    saved_files["full_dataset"] = p_full
    
    p_tr_f = os.path.join(out_dir, f"train_{subject}_full.csv")
    p_te_f = os.path.join(out_dir, f"test_{subject}_full.csv")
    X_tr_f.assign(target=y_tr_f).to_csv(p_tr_f, index=False)
    X_te_f.assign(target=y_te_f).to_csv(p_te_f, index=False)
    saved_files["train_full"] = p_tr_f
    saved_files["test_full"] = p_te_f
    
    return saved_files

if __name__ == "__main__":
    for subj in ["mat", "por"]:
        paths = split_and_save_data(subject=subj)
        print(f"Processed {subj}:")
        for k, v in paths.items():
            print(f"  {k}: {os.path.basename(v)}")
