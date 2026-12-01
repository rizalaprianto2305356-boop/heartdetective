"""
============================================================
Heart Detective
------------------------------------------------------------
File    : reset_service.py
Version : 2.0.0

Description
-----------
Clears all trial records inside data/player_records/heart_detective.db
and resets all patient progression back to Visit 1 while preserving
validated AHP weights and trained NLP models.
============================================================
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import streamlit as st

DB_PATH = Path("data/player_records/heart_detective.db")
PATIENTS_DIR = Path("data/patients")

TRIAL_TABLES = (
    "assessment_results",
    "game_logs",
    "game_sessions",
    "nlp_results",
    "player_responses",
    "players",
    "rule_results",
)


def reset_all_game_progress() -> int:
    """
    Kosongkan seluruh tabel percobaan di heart_detective.db,
    reset progres seluruh pasien ke Visit 1, dan bersihkan st.session_state.
    """
    # 1. Kosongkan tabel di SQLite database
    if DB_PATH.exists():
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            for table in TRIAL_TABLES:
                try:
                    cursor.execute(f"DELETE FROM {table};")
                except sqlite3.OperationalError:
                    pass
            try:
                cursor.execute("DELETE FROM sqlite_sequence;")
            except sqlite3.OperationalError:
                pass
            conn.commit()

    # 2. Reset progres seluruh pasien ke Visit 1
    reset_count = 0
    if PATIENTS_DIR.exists():
        for patient_file in sorted(PATIENTS_DIR.glob("*.json")):
            try:
                data = json.loads(patient_file.read_text(encoding="utf-8"))
                data["current_visit"] = 0
                data["completed_visits"] = []
                if isinstance(data.get("visits"), list):
                    for idx, visit in enumerate(data["visits"]):
                        if isinstance(visit, dict):
                            visit["completed"] = False
                            visit["unlocked"] = idx == 0
                            visit.pop("score", None)
                            visit.pop("final_score", None)
                patient_file.write_text(
                    json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
                reset_count += 1
            except Exception:
                continue

    # 3. Bersihkan seluruh state sesi di Streamlit
    for key in list(st.session_state.keys()):
        del st.session_state[key]

    return reset_count