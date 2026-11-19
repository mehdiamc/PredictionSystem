import os
import pandas as pd
import numpy as np

mat_path = "data/raw/student-mat.csv"
por_path = "data/raw/student-por.csv"

df_mat = pd.read_csv(mat_path, sep=';')
df_por = pd.read_csv(por_path, sep=';')

print("--- Math Dataset ---")
print(f"Shape: {df_mat.shape}")
print(f"Missing values count: {df_mat.isnull().sum().sum()}")
print(f"Duplicate rows: {df_mat.duplicated().sum()}")
print(df_mat.dtypes.value_counts())

print("\n--- Portuguese Dataset ---")
print(f"Shape: {df_por.shape}")
print(f"Missing values count: {df_por.isnull().sum().sum()}")
print(f"Duplicate rows: {df_por.duplicated().sum()}")
print(df_por.dtypes.value_counts())

# Check target G3 distribution in both
def categorize_grade(g):
    if g < 10:
        return 'faible'
    elif g <= 13:
        return 'moyen'
    else:
        return 'élevé'

df_mat['target'] = df_mat['G3'].apply(categorize_grade)
print("\nMath G3 distribution by class:")
print(df_mat['target'].value_counts(normalize=True).round(3) * 100)
print(df_mat['target'].value_counts())

df_por['target'] = df_por['G3'].apply(categorize_grade)
print("\nPortuguese G3 distribution by class:")
print(df_por['target'].value_counts(normalize=True).round(3) * 100)
print(df_por['target'].value_counts())

# Correlation of G1, G2 with G3
print("\nCorrelations with G3 (Math):")
print(df_mat[['G1', 'G2', 'G3']].corr().round(3))
