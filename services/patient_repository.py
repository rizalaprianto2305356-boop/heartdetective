"""
============================================================
Heart Detective
------------------------------------------------------------
File    : patient_repository.py
Author  : Heart Detective Team
Version : 2.1.0

Description
-----------
Repository responsible for loading Patient objects from JSON
files and isolating per-player visit progression in session_state
so concurrent online players never overwrite each other.
============================================================
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import streamlit as st

from models.patient import Patient


class PatientRepository:
    """Repository responsible for loading and isolating player patient progress."""

    def __init__(self, data_directory: Path):
        self.data_directory = Path(data_directory)
        if not self.data_directory.exists():
            raise FileNotFoundError(
                f"Patient directory not found:\n{self.data_directory}"
            )

    def load_all(self) -> list[Patient]:
        patients = []
        for file in sorted(self.data_directory.glob("*.json")):
            patients.append(self._load_patient(file))
        return patients

    def load_first(self) -> Patient:
        patients = self.load_all()
        if not patients:
            raise RuntimeError("No patients found.")
        return patients[0]

    def load_by_id(self, patient_id: str) -> Patient:
        file = self.data_directory / f"{patient_id}.json"
        if not file.exists():
            raise FileNotFoundError(f"Patient '{patient_id}' not found.")
        return self._load_patient(file)

    def save(self, patient: Patient) -> None:
        """Simpan progres kunjungan per-sesi di st.session_state (aman multi-user)."""
        progress_store: dict[str, Any] = st.session_state.setdefault(
            "_player_patient_progress", {}
        )
        progress_store[patient.id] = {
            "current_visit": patient.current_visit,
            "unlocked": patient.unlocked,
            "visits": {
                visit.id: {
                    "unlocked": visit.unlocked,
                    "completed": visit.completed,
                    "score": visit.score,
                }
                for visit in patient.visits
            },
        }

    def __len__(self) -> int:
        return len(self.load_all())

    def _load_patient(self, file: Path) -> Patient:
        with open(file, "r", encoding="utf-8") as f:
            data = copy.deepcopy(json.load(f))

        progress_store: dict[str, Any] = st.session_state.get(
            "_player_patient_progress", {}
        )
        saved = progress_store.get(data.get("id", ""))
        if isinstance(saved, dict):
            data["current_visit"] = saved.get("current_visit", data.get("current_visit", 0))
            data["unlocked"] = saved.get("unlocked", data.get("unlocked", False))
            visit_overrides = saved.get("visits", {})
            for visit in data.get("visits", []):
                ov = visit_overrides.get(visit.get("id"))
                if isinstance(ov, dict):
                    visit["unlocked"] = ov.get("unlocked", visit.get("unlocked", False))
                    visit["completed"] = ov.get("completed", visit.get("completed", False))
                    if "score" in ov:
                        visit["score"] = ov["score"]

        return Patient.from_dict(data)