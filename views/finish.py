"""Auto-finalize encounter, sync to Google Sheets, and return directly to patient list."""
from __future__ import annotations

from pathlib import Path
import streamlit as st

from core.navigation import go_to, PAGE_HOME, selected_patient, selected_visit
from services.gsheet_sync_service import sync_session_to_gsheet
from services.patient_repository import PatientRepository
from services.session_recorder import get_recorder


def finalize_and_return_home() -> None:
    """Persist completed visit, finalize SQLite session, sync to Google Sheets, and return to Home."""
    patient_id = selected_patient()
    visit_id = selected_visit()
    result = st.session_state.get("assessment_result", {})
    score = result.get("final_percentage")

    if patient_id and visit_id:
        marker = f"completed_{patient_id}_{visit_id}"
        if not st.session_state.get(marker):
            repo = PatientRepository(Path("data/patients"))
            patient = repo.load_by_id(patient_id)
            visit = next((item for item in patient.visits if item.id == visit_id), None)
            if visit is not None:
                visit.completed = True
                if score is not None:
                    visit.score = float(score)

                current_index = next(
                    (i for i, item in enumerate(patient.visits) if item.id == visit_id),
                    None,
                )
                if current_index is not None and current_index + 1 < len(patient.visits):
                    patient.visits[current_index + 1].unlocked = True
                    patient.current_visit = current_index + 1

                repo.save(patient)
            st.session_state[marker] = True

    session_id = st.session_state.get("session_id")
    if session_id:
        recorder = get_recorder()
        recorder.update_session_status(session_id, "COMPLETED")
        try:
            recorder.export_session_json(session_id)
        except Exception:
            pass
        # Kirim otomatis ke Google Sheets secara permanen
        sync_session_to_gsheet(session_id)

    for key in (
        "selected_patient",
        "selected_visit",
        "selected_case",
        "session_id",
        "assessment_result",
        "ecg_notes",
        "selected_diagnosis",
        "diagnostic_reasoning",
        "selected_decision",
        "decision_reasoning",
    ):
        st.session_state.pop(key, None)

    go_to(PAGE_HOME)


def show() -> None:
    finalize_and_return_home()