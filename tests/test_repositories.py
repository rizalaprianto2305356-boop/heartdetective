from pathlib import Path

from services.case_repository import CaseRepository
from services.patient_repository import PatientRepository


def test_case_repository_loads_case001():
    case = CaseRepository(Path('cases')).load('case001')
    assert case.id == 'case001'
    assert case.version == '1.2'


def test_patient_repository_loads_patient001_and_visits():
    patient = PatientRepository(Path('data/patients')).load_by_id('patient001')
    assert patient.id == 'patient001'
    assert patient.total_visits == 3
    assert patient.active_visit.case_id == 'case001'
    assert patient.active_visit.unlocked is True
