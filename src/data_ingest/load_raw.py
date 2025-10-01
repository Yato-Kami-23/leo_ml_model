# src/data_ingest/load_raw.py
import os
from pathlib import Path
import pandas as pd
from ..config import cfg
from ..utils.io import read_excel_if_exists, save_parquet, ensure_dir

RAW_DIR = Path(cfg["data"]["raw_dir"])
INTERIM_DIR = Path(cfg["data"]["interim_dir"])
ensure_dir(INTERIM_DIR)

# mapping: key -> filename in raw folder (update if filenames differ)
FILES = {
    "profiles": "student_or_staff_profiles.xlsx",
    "card_swipes": "campus_card_swipes.xlsx",
    "wifi": "wifi_associations_logs.xlsx",
    "library": "library_checkouts.xlsx",
    "lab_bookings": "lab_bookings.xlsx",
    "notes": "free_text_notes (helpdesk or RSVPs).xlsx",  # adapt if necessary
    "face_embeddings": "face_embeddings.xlsx",
    "cctv": "cctv_frames.xlsx",
}

def standardize_cols(df):
    df = df.copy()
    df.columns = df.columns.str.lower().str.strip().str.replace(" ", "_")
    return df

def load_all_raw():
    dfs = {}
    for key, fname in FILES.items():
        file_path = RAW_DIR / fname
        df = read_excel_if_exists(file_path)
        if df is not None:
            df = standardize_cols(df)
            dfs[key] = df
            # save interim parquet for faster reuse
            save_parquet(df, INTERIM_DIR / f"{key}.parquet")
        else:
            print(f"[load_raw] warning: {key} missing at {file_path}")
    return dfs

if __name__ == "__main__":
    load_all_raw()
