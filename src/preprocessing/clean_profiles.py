# src/preprocessing/clean_profiles.py
import pandas as pd

def clean_profiles(df):
    df = df.copy()
    # Normalize common identity columns:
    for c in ["student_id", "studentid", "id", "staff_id"]:
        if c in df.columns and "student_id" not in df.columns:
            df = df.rename(columns={c: "student_id"})
    # Strip whitespace
    str_cols = df.select_dtypes(include="object").columns
    for c in str_cols:
        df[c] = df[c].astype(str).str.strip().replace({"nan":"", "None":""})
    return df
