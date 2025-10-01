# src/prediction/missing_state_predictor.py
import pandas as pd
from datetime import timedelta

def last_known_location(unified_logs_df, student_id):
    df = unified_logs_df.copy()
    df = df[df["student_id"] == student_id]
    if df.empty:
        return None, None
    last = df.sort_values("timestamp").iloc[-1]
    return last["location"], last["timestamp"]

def check_inactivity_alert(unified_logs_df, student_id, inactivity_hours=12, now=None):
    now = pd.Timestamp.now() if now is None else pd.to_datetime(now)
    last_loc, last_ts = last_known_location(unified_logs_df, student_id)
    if last_ts is pd.NaT or last_ts is None:
        return True, f"No records for {student_id}."
    delta = now - pd.to_datetime(last_ts)
    if delta > pd.Timedelta(hours=inactivity_hours):
        return True, f"Entity {student_id} last seen at {last_ts} in {last_loc} ({delta} ago)."
    return False, f"Entity {student_id} last seen {delta} ago at {last_loc}."
