"""
Data loading and validation module.
Responsible for importing raw CSV datasets, checking file existence, verifying separators,
and providing comprehensive data summary information.
"""

import os
import pandas as pd
from typing import Tuple, Dict, Any, Optional

DEFAULT_RAW_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "raw"))

def detect_separator(file_path: str) -> str:
    """Detect whether CSV uses semicolon or comma delimiter."""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        first_line = f.readline()
        if ";" in first_line:
            return ";"
        return ","

def load_raw_dataset(subject: str = "mat", raw_dir: Optional[str] = None) -> pd.DataFrame:
    """
    Load raw student dataset for a specified subject.
    
    Args:
        subject: 'mat' for Mathematics (395 records) or 'por' for Portuguese (649 records).
        raw_dir: Optional path to raw data directory.
        
    Returns:
        pd.DataFrame containing the raw data.
    """
    data_dir = raw_dir or DEFAULT_RAW_DIR
    filename = f"student-{subject.lower()}.csv"
    file_path = os.path.join(data_dir, filename)
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(
            f"Dataset file not found at: {file_path}. "
            f"Please run the download script first."
        )
        
    sep = detect_separator(file_path)
    df = pd.read_csv(file_path, sep=sep, encoding="utf-8")
    return df

def get_dataset_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute structured statistics and data quality metrics for the dataset.
    """
    summary = {
        "n_rows": int(df.shape[0]),
        "n_columns": int(df.shape[1]),
        "missing_values_total": int(df.isnull().sum().sum()),
        "missing_per_column": df.isnull().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
        "categorical_columns": list(df.select_dtypes(include=["object"]).columns),
        "numerical_columns": list(df.select_dtypes(include=["int64", "float64"]).columns),
    }
    return summary

if __name__ == "__main__":
    for subj in ["mat", "por"]:
        df = load_raw_dataset(subj)
        summary = get_dataset_summary(df)
        print(f"Loaded {subj}: shape={df.shape}, missing={summary['missing_values_total']}, duplicates={summary['duplicate_rows']}")
