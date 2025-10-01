# src/fusion/merge_logs_to_timeline.py
import pandas as pd
from ..preprocessing.normalize_timestamps import normalize_timestamps

COMMON_OUTPUT_COLS = ["student_id", "timestamp", "source", "location", "detail", "confidence", "provenance"]

def tag_and_select(df, source_name, entity_col="student_id", location_col=None, detail_cols=None, default_conf=1.0, provenance=None):
    df = df.copy()
    df = normalize_timestamps(df)
    df["source"] = source_name
    if entity_col not in df.columns:
        df["student_id"] = None
    else:
        df["student_id"] = df[entity_col]
    if location_col and location_col in df.columns:
        df["location"] = df[location_col]
    else:
        df["location"] = None
    if detail_cols:
        df["detail"] = df[detail_cols].astype(str).agg(" | ".join, axis=1)
    else:
        df["detail"] = None
    df["confidence"] = default_conf
    df["provenance"] = provenance or source_name
    out_cols = ["student_id", "timestamp", "source", "location", "detail", "confidence", "provenance"]
    return df[out_cols]

def merge_all(swipes=None, wifi=None, library=None, labs=None, cctv=None, notes=None):
    parts = []
    if swipes is not None:
        parts.append(tag_and_select(swipes, "card_swipe", entity_col="student_id", location_col="location_id", detail_cols=["card_id"], provenance="card_swipe"))
    if wifi is not None:
        parts.append(tag_and_select(wifi, "wifi", entity_col="student_id", location_col="ap_id", detail_cols=["device_hash"], provenance="wifi"))
    if library is not None:
        parts.append(tag_and_select(library, "library", entity_col="student_id", location_col="library_id", detail_cols=["book_id"], provenance="library"))
    if labs is not None:
        parts.append(tag_and_select(labs, "lab_booking", entity_col="student_id", location_col="lab_id", detail_cols=["booking_id"], provenance="lab_booking"))
    if cctv is not None:
        parts.append(tag_and_select(cctv, "cctv", entity_col="student_id", location_col="camera_id", detail_cols=["face_id"], provenance="cctv"))
    if notes is not None:
        parts.append(tag_and_select(notes, "notes", entity_col="student_id", location_col=None, detail_cols=["note_text"] if "note_text" in notes.columns else None, provenance="notes"))

    if not parts:
        return pd.DataFrame(columns=COMMON_OUTPUT_COLS)
    all_logs = pd.concat(parts, ignore_index=True, sort=False)
    all_logs = all_logs.sort_values(by="timestamp").reset_index(drop=True)
    return all_logs
