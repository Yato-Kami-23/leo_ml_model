# src/embeddings/load_embeddings.py
import pandas as pd
import numpy as np
from pathlib import Path
from ..config import cfg

def load_face_embeddings(path=None):
    """
    Accepts:
     - CSV/parquet where each row has 'face_id' and either:
       - embedding columns embedding_0 ... embedding_N
       - OR a single column 'embedding' with stringified comma-separated numbers
    Returns DataFrame with 'face_id' and numpy array in column 'embedding_vec'
    """
    if path is None:
        path = Path(cfg["data"]["raw_dir"]) / "face_embeddings.xlsx"
    df = pd.read_excel(path) if str(path).lower().endswith((".xls", ".xlsx")) else pd.read_csv(path)
    df.columns = df.columns.str.lower().str.strip()
    if "face_id" not in df.columns:
        # try to guess
        if "id" in df.columns: df = df.rename(columns={"id":"face_id"})
    # combine embedding columns if present
    emb_cols = [c for c in df.columns if c.startswith("embedding_") or c.startswith("emb_")]
    if emb_cols:
        df["embedding_vec"] = df[emb_cols].values.tolist()
    elif "embedding" in df.columns:
        # embedding stored as string like "[0.1, 0.2, ...]"
        def parse_e(s):
            try:
                if isinstance(s, str):
                    s2 = s.strip().lstrip("[").rstrip("]")
                    return [float(x) for x in s2.split(",") if x.strip()!=""]
                elif isinstance(s, (list, tuple)):
                    return list(s)
                else:
                    return []
            except Exception:
                return []
        df["embedding_vec"] = df["embedding"].apply(parse_e)
    else:
        df["embedding_vec"] = [[] for _ in range(len(df))]
    return df[["face_id", "embedding_vec"]]
