# src/timeline/generate_timeline.py
import pandas as pd

def generate_human_timeline(unified_logs_df, student_id, max_events=200):
    df = unified_logs_df.copy()
    df = df[df["student_id"] == student_id].sort_values("timestamp").head(max_events)
    if df.empty:
        return f"No events found for {student_id}."

    lines = []
    for _, r in df.iterrows():
        ts = pd.to_datetime(r["timestamp"])
        loc = r["location"] if pd.notna(r["location"]) else ""
        detail = str(r["detail"]) if pd.notna(r["detail"]) else ""
        src = r["source"]
        lines.append(f"{ts} — [{src}] {loc} {detail}".strip())
    summary = f"Timeline for {student_id} ({len(lines)} events):\n" + "\n".join(lines)
    return summary
