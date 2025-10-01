# src/preprocessing/normalize_timestamps.py
import pandas as pd
from dateutil import parser

COMMON_TS_COLS = ["timestamp", "time", "datetime", "ts"]

def normalize_timestamps(df, prefer_cols=None):
    df = df.copy()
    cols = prefer_cols or COMMON_TS_COLS
    found = False
    for c in df.columns:
        if c.lower() in cols:
            try:
                df["timestamp"] = pd.to_datetime(df[c], errors="coerce", infer_datetime_format=True)
                found = True
                break
            except Exception:
                continue
    if not found:
        # attempt to parse any column that looks like dates
        for c in df.columns:
            if df[c].dtype == object:
                parsed = pd.to_datetime(df[c], errors="coerce", infer_datetime_format=True)
                if parsed.notna().sum() > 0:
                    df["timestamp"] = parsed
                    found = True
                    break
    # if still nothing, create timestamp as NaT
    if "timestamp" not in df.columns:
        df["timestamp"] = pd.NaT
    # ensure timezone-naive pandas timestamps
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    return df
