# src/entity_resolution/build_entity_map.py
import pandas as pd
import numpy as np
from ..config import cfg
from ..embeddings.load_embeddings import load_face_embeddings
from sklearn.metrics.pairwise import cosine_similarity

def build_direct_map(profiles_df):
    """
    Build simple direct maps from profile columns if available:
     - card_id -> student_id
     - device_hash -> student_id
     - face_id -> student_id
    """
    mapping = {}
    df = profiles_df.copy()
    for col in ["card_id", "device_hash", "face_id", "email"]:
        if col in df.columns:
            subset = df[[col, "student_id"]].dropna()
            for _, r in subset.iterrows():
                mapping.setdefault(col, {})[str(r[col])] = r["student_id"]
    return mapping

def match_face_by_embedding(face_row, profiles_embeddings_df, threshold=0.6):
    """
    face_row.embedding_vec => compare against profiles_embeddings_df.embedding_vec using cosine similarity
    Returns student_id if a match found, else None
    """
    try:
        vec = np.array(face_row["embedding_vec"], dtype=float).reshape(1, -1)
        profile_vecs = np.array([np.array(v, dtype=float) for v in profiles_embeddings_df["embedding_vec"].tolist()])
        if profile_vecs.size == 0:
            return None, 0.0
        sims = cosine_similarity(vec, profile_vecs)[0]
        best_idx = int(np.argmax(sims))
        best_sim = float(sims[best_idx])
        if best_sim >= threshold:
            return profiles_embeddings_df.iloc[best_idx]["student_id"], best_sim
    except Exception as e:
        pass
    return None, 0.0

def build_entity_map(profiles_df, face_embeddings_df=None, emb_threshold=0.6):
    """
    Return DataFrame mapping: student_id, card_id, device_hash, face_id, confidence, provenance
    """
    profiles = profiles_df.copy()
    # ensure student_id exists
    if "student_id" not in profiles.columns:
        raise ValueError("profiles must contain student_id column")
    rows = []
    direct = build_direct_map(profiles)
    # If profiles already have face embedding vectors, use them
    # Build a dataframe of profiles that have face embeddings (if present in face_embeddings_df)
    if face_embeddings_df is not None:
        # join by face_id if present
        if "face_id" in profiles.columns:
            pe = profiles.merge(face_embeddings_df, on="face_id", how="left")
        else:
            pe = profiles.copy()
            pe["embedding_vec"] = [[]]*len(pe)
    else:
        pe = profiles.copy()
        pe["embedding_vec"] = [[]]*len(pe)

    # For each profile create mapping
    for _, r in profiles.iterrows():
        sid = r["student_id"]
        row = {"student_id": sid, "card_id": r.get("card_id", None), "device_hash": r.get("device_hash", None),
               "face_id": r.get("face_id", None), "confidence": 1.0, "provenance": "direct_profile"}
        rows.append(row)

    # Also include face embeddings that are in embedding file but not linked to profile:
    if face_embeddings_df is not None:
        # any face ids not in profiles? try to match via embedding to profiles
        unlinked = face_embeddings_df[~face_embeddings_df["face_id"].isin(profiles.get("face_id", []))]
        for _, fr in unlinked.iterrows():
            sid, sim = match_face_by_embedding(fr, pe, threshold=emb_threshold)
            if sid:
                rows.append({"student_id": sid, "card_id": None, "device_hash": None,
                             "face_id": fr["face_id"], "confidence": sim, "provenance": "embedding_match"})
            else:
                rows.append({"student_id": None, "card_id": None, "device_hash": None,
                             "face_id": fr["face_id"], "confidence": 0.0, "provenance": "unmatched_embedding"})
    emap = pd.DataFrame(rows)
    # keep unique by face_id / card_id / device_hash
    return emap
