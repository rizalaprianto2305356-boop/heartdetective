"""
============================================================
Heart Detective
------------------------------------------------------------
File    : ecg.py
Version : 2.3.0

D2 — Diagnostic Test Interpretation

Responsibilities
----------------
- Display standardized medical ECG recording
- Allow learner to interpret ECG parameters with clinical distractors
- Restore previous D2 selections & notes when navigating back
- Capture D2 evidence & record logs/notes
- Navigate between Medical Record and Diagnosis
============================================================
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from components.ecg_viewer import render_ecg_viewer
from components.navigation_bar import render_navigation_bar

from core.navigation import (
    PAGE_MEDICAL_RECORD,
    PAGE_DIAGNOSIS,
    go_to,
    selected_case,
    selected_patient,
)

from services.case_repository import CaseRepository
from services.patient_repository import PatientRepository
from services.assessment_service import (
    initialize_assessment,
    set_domain_evidence,
)
from services.session_recorder import get_recorder


# ==========================================================
# D2 OPTIONS (ALIGNED WITH IMPULSE FORMATION ARRHYTHMIA)
# ==========================================================

RHYTHM_OPTIONS = [
    "Teratur (Regular)",
    "Tidak teratur — terdapat denyut prematur (Irregular with premature beats)",
    "Tidak teratur — mengikuti pola pernapasan (Sinus arrhythmia pattern)",
    "Sangat tidak teratur tanpa pola (Irregularly irregular)",
    "Teratur dengan episode jeda henti sinus (Sinus pause/arrest)",
]

P_WAVE_OPTIONS = [
    "Normal (positif di Lead II, selalu diikuti QRS)",
    "Tidak tampak sebelum denyut prematur tertentu",
    "Tidak dapat diidentifikasi (garis dasar keriting / fibrilasi)",
    "Bentuk berbeda/runcing pada denyut prematur (fokus atrium)",
    "Terbalik (retrograde) di depan atau di belakang kompleks QRS",
    "Berbentuk gigi gergaji teratur (saw-tooth)",
]

QRS_OPTIONS = [
    "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
    "Melebar (> 0,12 detik / > 3 kotak kecil) hanya pada denyut prematur",
    "Melebar (> 0,12 detik / > 3 kotak kecil) pada seluruh kompleks QRS",
    "Sempit dengan gelombang S dalam di semua sadapan (variasi aksis)",
]

PREMATURE_BEAT_OPTIONS = [
    "Tidak ada denyut prematur",
    "Ada — Ventrikel Ekstrasistol (VES/PVC) tunggal / sporadis",
    "Ada — Ventrikel Ekstrasistol berpola (Bigemini / Trigemini / Couplet)",
    "Ada — Atrial Ekstrasistol (AES/PAC) dengan QRS sempit",
    "Ada — Junctional Ekstrasistol (JES) dengan gelombang P terbalik",
]

ECG_INTERPRETATION_OPTIONS = [
    "Irama Sinus Normal (Normal Sinus Rhythm)",
    "Aritmia Nodus SA (Sinus Takikardia / Bradikardia / Sinus Aritmia)",
    "Aritmia Fokus Atrium (AF / Atrial Flutter / PAC)",
    "Aritmia Fokus AV Junctional (Junctional Rhythm / JES)",
    "Aritmia Fokus Supraventrikel (SVT / SVES)",
    "Aritmia Fokus Ventrikel (VES/PVC / Ventrikel Takikardi)",
]


# ==========================================================
# HELPERS
# ==========================================================

def _load_patient():
    """Load selected patient from repository."""

    patient_id = selected_patient()

    if not patient_id:
        return None

    repository = PatientRepository(Path("data/patients"))
    return repository.load_by_id(patient_id)


def _load_case(case_id: str):
    """Load clinical case from repository."""

    repository = CaseRepository(Path("cases"))
    return repository.load(case_id)


def _radio_index(options: list[str], saved_value: str | None) -> int:
    """Return index of saved_value in options, defaulting to 0."""
    if saved_value in options:
        return options.index(saved_value)
    return 0


# ==========================================================
# MAIN VIEW
# ==========================================================

def show() -> None:
    """
    Display ECG interpretation page.
    """

    patient = _load_patient()

    if patient is None:
        st.error("Pasien belum dipilih atau tidak ditemukan.")
        return

    case_id = selected_case()

    if not case_id:
        visit = patient.active_visit
        if visit is None:
            st.error("Kunjungan pasien tidak ditemukan.")
            return
        case_id = visit.case_id

    case = _load_case(case_id)

    if case is None:
        st.error(f"Kasus '{case_id}' tidak ditemukan.")
        return

    assessment = initialize_assessment(case.id)
    saved_d2 = assessment.get("evidence", {}).get("D2", {})

    # ======================================================
    # HEADER
    # ======================================================

    st.title("📈 ECG Interpretation")

    st.caption(
        "Amati rekaman ECG pada grid kertas standar, "
        "kemudian tentukan karakteristik gelombangnya."
    )

    st.divider()

    # ======================================================
    # PATIENT CONTEXT
    # ======================================================

    st.subheader("👤 Patient")

    display_name = getattr(patient, "display_name", None)
    if display_name:
        st.write(f"**Pasien:** {display_name}")

    st.write(f"**Case:** {case.id}")

    st.divider()

    # ======================================================
    # ECG VIEWER
    # ======================================================

    render_ecg_viewer(case)

    st.divider()

    # ======================================================
    # D2 — INTERPRETATION
    # ======================================================

    st.subheader("🧠 D2 — Diagnostic Test Interpretation")

    st.markdown(
        """
        Interpretasikan rekaman ECG berdasarkan pengukuran kotak kecil/besar
        dan karakteristik gelombang pada strip di atas.
        """
    )

    rhythm = st.radio(
        "1. Bagaimana karakteristik irama (rhythm) ECG?",
        options=RHYTHM_OPTIONS,
        index=_radio_index(RHYTHM_OPTIONS, saved_d2.get("rhythm")),
        key=f"ecg_rhythm_{case.id}",
    )

    p_wave = st.radio(
        "2. Bagaimana karakteristik gelombang P (P wave)?",
        options=P_WAVE_OPTIONS,
        index=_radio_index(P_WAVE_OPTIONS, saved_d2.get("p_wave")),
        key=f"ecg_p_wave_{case.id}",
    )

    qrs = st.radio(
        "3. Bagaimana karakteristik kompleks QRS?",
        options=QRS_OPTIONS,
        index=_radio_index(QRS_OPTIONS, saved_d2.get("qrs")),
        key=f"ecg_qrs_{case.id}",
    )

    premature_beat = st.radio(
        "4. Apakah terdapat denyut prematur (ekstrasistol)?",
        options=PREMATURE_BEAT_OPTIONS,
        index=_radio_index(PREMATURE_BEAT_OPTIONS, saved_d2.get("premature_beat")),
        key=f"ecg_premature_beat_{case.id}",
    )

    overall_interpretation = st.radio(
        "5. Bagaimana kesimpulan kelompok irama / fokus impuls ECG?",
        options=ECG_INTERPRETATION_OPTIONS,
        index=_radio_index(ECG_INTERPRETATION_OPTIONS, saved_d2.get("overall_interpretation")),
        key=f"ecg_interpretation_{case.id}",
    )

    st.markdown("### Catatan Interpretasi")

    ecg_notes = st.text_area(
        "Jelaskan temuan ECG yang Anda amati.",
        value=saved_d2.get("notes", ""),
        placeholder=(
            "Contoh: Jelaskan keteraturan R-R, estimasi frekuensi nadi, "
            "keberadaan gelombang P, lebar kompleks QRS (dalam kotak kecil/detik), "
            "dan adanya denyut prematur."
        ),
        height=150,
        key=f"ecg_notes_{case.id}",
    )

    st.divider()

    # ======================================================
    # D2 PREVIEW
    # ======================================================

    st.subheader("D2 Evidence Preview")

    preview_col1, preview_col2 = st.columns(2)

    with preview_col1:
        st.markdown(f"**Rhythm:** {rhythm}")
        st.markdown(f"**P Wave:** {p_wave}")
        st.markdown(f"**QRS:** {qrs}")

    with preview_col2:
        st.markdown(f"**Premature Beat:** {premature_beat}")
        st.markdown(f"**Overall:** {overall_interpretation}")

    if ecg_notes.strip():
        st.markdown("**Catatan:**")
        st.write(ecg_notes.strip())

    # ======================================================
    # NAVIGATION
    # ======================================================

    if render_navigation_bar(
        prev_page=PAGE_MEDICAL_RECORD,
        prev_label="Sebelumnya",
        next_label="Lanjut ke Diagnosis",
        key_prefix="ecg",
    ):
        d2_payload = {
            "rhythm": rhythm,
            "p_wave": p_wave,
            "qrs": qrs,
            "premature_beat": premature_beat,
            "overall_interpretation": overall_interpretation,
            "notes": ecg_notes.strip(),
        }

        set_domain_evidence("D2", d2_payload)

        session_id = st.session_state.get("session_id")
        if session_id:
            recorder = get_recorder()
            recorder.log_gameplay_action(
                session_id=session_id,
                stage="ECG",
                domain="D2",
                action_type="submit_ecg_interpretation",
                payload=d2_payload,
            )
            if ecg_notes.strip():
                recorder.save_player_response(
                    session_id=session_id,
                    stage="ECG_NOTES",
                    domain="D2",
                    raw_text=ecg_notes.strip(),
                )

        st.session_state["ecg_submitted"] = True
        go_to(PAGE_DIAGNOSIS)