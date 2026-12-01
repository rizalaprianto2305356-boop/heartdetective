import json
from pathlib import Path

from services.patient_repository import PatientRepository


def test_patient_repository_save_persists_visit_progress(tmp_path):
    source = Path("data/patients/patient001.json")
    target = tmp_path / source.name
    target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")

    repo = PatientRepository(tmp_path)
    patient = repo.load_by_id("patient001")
    patient.visits[0].completed = True
    patient.visits[0].score = 82.5
    patient.visits[1].unlocked = True
    patient.current_visit = 1
    repo.save(patient)

    saved = json.loads(target.read_text(encoding="utf-8"))
    assert saved["current_visit"] == 1
    assert saved["visits"][0]["completed"] is True
    assert saved["visits"][0]["score"] == 82.5
    assert saved["visits"][1]["unlocked"] is True
