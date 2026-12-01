from pathlib import Path

import streamlit as st

from services.patient_repository import PatientRepository
from components.patient_card import render_patient_card

repo = PatientRepository(
    Path("data/patients")
)

patient = repo.load_first()

render_patient_card(patient)