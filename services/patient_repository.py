"""
============================================================
Heart Detective
------------------------------------------------------------
File    : patient_repository.py
Author  : Heart Detective Team
Version : 2.0.0

Description
-----------
Repository responsible for loading Patient objects
from JSON files.
============================================================
"""

from __future__ import annotations

import json
from pathlib import Path

from models.patient import Patient


class PatientRepository:
    """
    Repository responsible for loading patient data.
    """

    def __init__(self, data_directory: Path):

        self.data_directory = Path(data_directory)

        if not self.data_directory.exists():
            raise FileNotFoundError(
                f"Patient directory not found:\n{self.data_directory}"
            )

    # ======================================================
    # Public API
    # ======================================================

    def load_all(self) -> list[Patient]:
        """
        Load all patient JSON files.
        """

        patients = []

        for file in sorted(
            self.data_directory.glob("*.json")
        ):

            patients.append(
                self._load_patient(file)
            )

        return patients

    def load_first(self) -> Patient:
        """
        Load the first available patient.
        """

        patients = self.load_all()

        if not patients:
            raise RuntimeError(
                "No patients found."
            )

        return patients[0]

    def load_by_id(
        self,
        patient_id: str,
    ) -> Patient:
        """
        Load one patient by ID.
        """

        file = (
            self.data_directory /
            f"{patient_id}.json"
        )

        if not file.exists():
            raise FileNotFoundError(
                f"Patient '{patient_id}' not found."
            )

        return self._load_patient(file)

    def save(self, patient: Patient) -> None:
        """Persist a Patient object back to its JSON file."""
        file = self.data_directory / f"{patient.id}.json"
        if not file.exists():
            raise FileNotFoundError(f"Patient '{patient.id}' not found.")

        data = {
            "id": patient.id,
            "name": patient.name,
            "age": patient.age,
            "gender": patient.gender,
            "occupation": patient.occupation,
            "avatar": patient.avatar,
            "description": patient.description,
            "personality": patient.personality,
            "history": patient.history,
            "current_visit": patient.current_visit,
            "unlocked": patient.unlocked,
            "visits": [
                {
                    "id": visit.id,
                    "visit_number": visit.visit_number,
                    "difficulty": visit.difficulty,
                    "title": visit.title,
                    "history": visit.history,
                    "learning_goals": visit.learning_goals,
                    "estimated_time": visit.estimated_time,
                    "case_id": visit.case_id,
                    "ecg_file": visit.ecg_file,
                    "unlocked": visit.unlocked,
                    "completed": visit.completed,
                    "score": visit.score,
                }
                for visit in patient.visits
            ],
        }

        temp_file = file.with_suffix(file.suffix + ".tmp")
        temp_file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temp_file.replace(file)

    def __len__(self) -> int:
        """
        Return the total number of patients.
        """

        return len(self.load_all())

    # ======================================================
    # Internal Helpers
    # ======================================================

    def _load_patient(
        self,
        file: Path,
    ) -> Patient:
        """
        Load one patient JSON file.
        """

        with open(
            file,
            "r",
            encoding="utf-8",
        ) as f:

            data = json.load(f)

        return Patient.from_dict(data)