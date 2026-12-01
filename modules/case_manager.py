import json
from pathlib import Path

import numpy as np

from models.clinical_case import ClinicalCase


class CaseManager:

    def __init__(self):

        self.project_root = Path(__file__).resolve().parent.parent

        self.data_dir = self.project_root / "data"

        self.case_dir = self.project_root / "cases"

        self.asset_dir = self.project_root / "assets"

    # ----------------------------------
    # Load JSON helper
    # ----------------------------------

    def _load_json(self, filepath):

        with open(filepath, "r", encoding="utf-8") as f:

            return json.load(f)

    # ----------------------------------
    # Load Patient
    # ----------------------------------

    def _load_patient(self, patient_id):

        patients = self._load_json(
            self.data_dir / "patients.json"
        )

        for patient in patients:

            if patient["id"] == patient_id:

                return patient

        raise ValueError(
            f"Patient ID {patient_id} not found."
        )

    def _load_ecg(self, case_folder):

        ecg_path = case_folder / "ecg.npy"

        if not ecg_path.exists():

            raise FileNotFoundError(
                f"ECG file not found : {ecg_path}"
            )

        return np.load(ecg_path)

    # ----------------------------------
    # Main Loader
    # ----------------------------------

    def load_case(self, case_id):

        case_folder = self.case_dir / case_id.lower()

        case_json = self._load_json(
            case_folder / "case.json"
        )

        patient = self._load_patient(
            case_json["patient_id"]
    )

        ecg_signal = self._load_ecg(
            case_folder
        )

        clinical_case = ClinicalCase(

        patient=patient,

        metadata=case_json["metadata"],

        story=case_json["story"],

        characters=case_json["characters"],

        dialogue=case_json["dialogue"],

        clinical=case_json["clinical"],

        ecg_info=case_json["ecg"],

        ecg_signal=ecg_signal,

        learning=case_json["learning"],

        hidden_ai=case_json["hidden_ai"],

        evaluation=case_json["evaluation"]

    )

        return clinical_case