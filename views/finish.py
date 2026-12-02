"""Final result screen for the current encounter."""
from __future__ import annotations

from pathlib import Path
import streamlit as st

from core.navigation import go_to, PAGE_HOME, selected_patient, selected_visit
from services.patient_repository import PatientRepository
from services.session_recorder import get_recorder


def _persist_completion(result: dict) -> None:
    """Persist the completed encounter once, unlock the next visit, and finalize SQLite session."""
    patient_id = selected_patient()
    visit_id = selected_visit()
    score = result.get("final_percentage")
    if not patient_id or not visit_id or score is None:
        return

    marker = f"completed_{patient_id}_{visit_id}"
    if st.session_state.get(marker):
        return

    # 1. Perbarui progres kunjungan pasien di sesi pemain
    repo = PatientRepository(Path("data/patients"))
    patient = repo.load_by_id(patient_id)
    visit = next((item for item in patient.visits if item.id == visit_id), None)
    if visit is None:
        return

    visit.completed = True
    visit.score = float(score)

    current_index = next(
        (i for i, item in enumerate(patient.visits) if item.id == visit_id), None
    )
    if current_index is not None and current_index + 1 < len(patient.visits):
        patient.visits[current_index + 1].unlocked = True
        patient.current_visit = current_index + 1

    repo.save(patient)

    # 2. Finalisasi status sesi di SQLite (COMPLETED) & ekspor JSON sesi
    session_id = st.session_state.get("session_id")
    if session_id:
        recorder = get_recorder()
        recorder.update_session_status(session_id, "COMPLETED")
        try:
            recorder.export_session_json(session_id)
        except Exception:
            pass

    st.session_state[marker] = True


def _return_to_home() -> None:
    """Clear only current encounter state while preserving player identity & patient progress."""
    keys_to_clear = (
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
    )
    for key in keys_to_clear:
        st.session_state.pop(key, None)
    go_to(PAGE_HOME)


def show() -> None:
    st.title("🏁 Hasil Kasus")
    st.caption("Ringkasan akhir dari encounter yang baru saja diselesaikan.")
    st.divider()

    result = st.session_state.get("assessment_result", {})
    _persist_completion(result)
    score = result.get("final_percentage")

    if score is None:
        st.info("Belum ada nilai draft yang dapat ditampilkan.")
    else:
        st.metric("Nilai", f"{score:.1f}/100")

    st.write(f"Domain yang dinilai: **{result.get('scored_domain_count', 0)} / 6**")
    if result.get("weights_applied"):
        st.info("Bobot AHP sudah diterapkan. Status lulus/gagal masih belum ditetapkan.")
    else:
        st.warning("Bobot AHP belum diterapkan karena hasil expert judgment belum dimasukkan.")

    st.success("Encounter tersimpan. Progress kunjungan berikutnya diperbarui.")

    st.divider()
    if st.button("🏠 Kembali ke Daftar Pasien", use_container_width=True):
        _return_to_home()