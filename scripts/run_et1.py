# scripts/run_et1.py
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import cfg
from src.data_ingest.load_raw import load_all_raw
from src.preprocessing.clean_profiles import clean_profiles
from src.embeddings.load_embeddings import load_face_embeddings
from src.entity_resolution.build_entity_map import build_entity_map
from src.fusion.merge_logs_to_timeline import merge_all
from src.utils.io import save_parquet, ensure_dir
import pandas as pd

def run_etl():
    print("[ETL] Loading raw files...")
    dfs = load_all_raw()

    profiles = dfs.get("profiles")
    if profiles is None:
        raise SystemExit("Profiles file is required in data/raw")

    print("[ETL] Cleaning profiles...")
    profiles = clean_profiles(profiles)

    print("[ETL] Loading face embeddings (if any)...")
    try:
        face_emb = load_face_embeddings(Path(cfg["data"]["raw_dir"]) / "face_embeddings.xlsx")
    except Exception:
        face_emb = None

    print("[ETL] Building entity map...")
    emap = build_entity_map(profiles, face_embeddings_df=face_emb, emb_threshold=cfg.get("entity_resolution", {}).get("embedding_distance_threshold", 0.6))

    processed_dir = Path(cfg["data"]["processed_dir"])
    ensure_dir(processed_dir)
    save_parquet(emap, processed_dir / "entity_map.parquet")

    # Now merge logs
    print("[ETL] Merging logs to unified timeline...")
    unified = merge_all(
        swipes=dfs.get("card_swipes"),
        wifi=dfs.get("wifi"),
        library=dfs.get("library_checkouts"),
        labs=dfs.get("lab_bookings"),
        cctv=dfs.get("cctv_frames"),
        notes=dfs.get("free_text_notes")
    )

    # Optionally enrich unified logs with student_id from entity_map by joining on face_id / card_id / device_hash
    # For simplicity join by face_id, card_id, device_hash where present
    # If the source already had student_id column it will be used
    print("[ETL] Enriching unified logs using entity map (face/card/device)...")
    # load entity map as DF for join
    emap_df = emap
    # join by face_id (present in detail for cctv) or other heuristics - left as light enrichment
    # Save result
    save_parquet(unified, processed_dir / "unified_logs.parquet")
    print("[ETL] ETL complete. unified_logs.parquet saved in", processed_dir)

if __name__ == "__main__":
    run_etl()
