# src/utils/io.py
import os
from pathlib import Path
import pandas as pd

def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)

def read_excel_if_exists(path, sheet_name=0):
    p = Path(path)
    if not p.exists():
        print(f"[io] file not found: {path}")
        return None
    return pd.read_excel(p, sheet_name=sheet_name)

def save_parquet(df, path):
    ensure_dir(Path(path).parent)
    df.to_parquet(path, index=False)
    print(f"[io] saved parquet -> {path}")

def load_parquet(path):
    return pd.read_parquet(path)
