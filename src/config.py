# src/config.py
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]  # repo root
CONFIG_PATH = ROOT / "config.yaml"

def load_config():
    with open(CONFIG_PATH, "r") as f:
        cfg = yaml.safe_load(f)
    # make some paths absolute
    for k, v in cfg.get("data", {}).items():
        cfg["data"][k] = str((ROOT / v).resolve()) if not Path(v).is_absolute() else v
    return cfg

cfg = load_config()
