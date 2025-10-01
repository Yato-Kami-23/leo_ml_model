# src/api/app.py
from flask import Flask, request, render_template_string
import pandas as pd
from pathlib import Path
from ..config import cfg
from ..timeline.generate_timeline import generate_human_timeline
from ..prediction.missing_state_predictor import check_inactivity_alert

APP = Flask(__name__)

PROCESSED_DIR = Path(cfg["data"]["processed_dir"])
UNIFIED_PATH = PROCESSED_DIR / "unified_logs.parquet"

HOME_HTML = """
<!doctype html>
<title>Campus ER - Timeline</title>
<h1>Campus Entity Resolution - Timeline Demo</h1>
<form method="get">
  Select Student ID: <input type="text" name="student_id" value="{{student_id or ''}}">
  <input type="submit" value="Show">
</form>
<hr/>
{% if timeline %}
<pre>{{ timeline }}</pre>
<hr/>
<p><strong>Alert:</strong> {{ alert }}</p>
{% endif %}
"""

def load_unified():
    if not UNIFIED_PATH.exists():
        return None
    return pd.read_parquet(UNIFIED_PATH)

@APP.route("/", methods=["GET"])
def home():
    student_id = request.args.get("student_id")
    timeline = None
    alert = ""
    if student_id:
        df = load_unified()
        if df is None:
            timeline = "Unified logs not found. Run ETL first."
        else:
            timeline = generate_human_timeline(df, student_id)
            inactive, msg = check_inactivity_alert(df, student_id, inactivity_hours=cfg.get("alerts", {}).get("inactivity_hours", 12))
            alert = msg
    return render_template_string(HOME_HTML, timeline=timeline, alert=alert, student_id=student_id)

if __name__ == "__main__":
    APP.run(debug=True, port=8050)
