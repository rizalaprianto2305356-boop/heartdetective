"""
============================================================
Heart Detective
------------------------------------------------------------
File    : medical_record.py
Version : 2.3.0

D1 — Clinical Information

Responsibilities
----------------
- Display patient medical information & vital signs cards
- Capture relevant clinical information with clinical distractors
- Capture selected investigations with distractors
- Capture relevant clinical cues with distractors
- Restore previous D1 selections when navigating back
- Store D1 evidence & record gameplay log
- Navigate between Story and ECG
============================================================
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from components.navigation_bar import render_navigation_bar
from core.navigation import (
    PAGE_STORY,
    PAGE_ECG,
    go_to,
    selected_patient,
    selected_case,
)

from services.patient_repository import (
    PatientRepository,
)

from services.case_repository import (
    CaseRepository,
)

from services.assessment_service import (
    initialize_assessment,
    set_domain_evidence,
)

from services.session_recorder import get_recorder


# ==========================================================
# CONSTANTS
# ==========================================================

DEFAULT_INVESTIGATIONS = [
    "Medical History",
    "Vital Sign",
    "ECG",
]


# ==========================================================
# LOAD DATA
# ==========================================================

def _load_patient():
    """Load selected patient."""

    patient_id = selected_patient()

    if not patient_id:
        return None

    repository = PatientRepository(
        Path("data/patients")
    )

    return repository.load_by_id(
        patient_id
    )


def _load_case(patient):
    """Load case from selected case or active visit."""

    case_id = selected_case()

    if not case_id:
        visit = patient.active_visit

        if visit is None:
            return None

        case_id = visit.case_id

    repository = CaseRepository(
        Path("cases")
    )

    return repository.load(
        case_id
    )


# ==========================================================
# CLINICAL DATA HELPERS
# ==========================================================

def _get_clinical(case) -> dict:
    """Return clinical data safely."""

    clinical = getattr(
        case,
        "clinical",
        {},
    )

    if isinstance(clinical, dict):
        return clinical

    return {}


def _get_value(
    clinical: dict,
    *keys,
):
    """Return the first available clinical value."""

    for key in keys:
        if key in clinical:
            return clinical[key]

    return None


def _get_available_investigations(case):
    """
    Get investigations from case when available.
    """

    examinations = getattr(
        case,
        "available_examinations",
        None,
    )

    if examinations:
        return examinations

    return DEFAULT_INVESTIGATIONS


# ==========================================================
# MAIN PAGE
# ==========================================================

def show() -> None:
    """
    Display Medical Record page.
    """

    patient = _load_patient()

    if patient is None:
        st.error("Pasien belum dipilih atau tidak ditemukan.")
        return

    case = _load_case(patient)

    if case is None:
        st.error("Kasus pasien tidak ditemukan.")
        return

    assessment = initialize_assessment(case.id)
    saved_d1 = assessment.get("evidence", {}).get("D1", {})

    clinical = _get_clinical(case)

    # ======================================================
    # HEADER
    # ======================================================

    st.title("📋 Medical Record")

    st.caption(
        "Pelajari informasi pasien dan saring hanya "
        "temuan klinis yang relevan dengan keluhan jantung."
    )

    st.divider()

    # ======================================================
    # PATIENT INFORMATION
    # ======================================================

    st.subheader("👤 Informasi Pasien")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.write("**Nama**")
        st.write(patient.name)

    with col2:
        st.write("**Usia**")
        st.write(f"{patient.age} tahun")

    with col3:
        st.write("**Jenis Kelamin**")
        st.write(patient.gender)

    st.divider()

    # ======================================================
    # CHIEF COMPLAINT
    # ======================================================

    st.subheader("❤️ Keluhan Utama")

    chief_complaint = clinical.get("chief_complaint", [])

    if isinstance(chief_complaint, list):
        for complaint in chief_complaint:
            st.write(f"• {complaint}")
    elif chief_complaint:
        st.write(chief_complaint)
    else:
        st.info("Keluhan utama belum tersedia.")

    # ======================================================
    # GENERAL CONDITION
    # ======================================================

    general = clinical.get("general")

    if general:
        st.subheader("🩺 Kondisi Umum")

        if isinstance(general, dict):
            for key, value in general.items():
                label = str(key).replace("_", " ").title()
                st.write(f"**{label}:** {value}")
        else:
            st.write(general)

    # ======================================================
    # VITAL SIGNS
    # ======================================================

    st.subheader("📊 Vital Signs")

    vitals = {}
    if isinstance(clinical.get("vital_signs"), dict):
        vitals = clinical["vital_signs"]
    elif isinstance(getattr(case, "vital_signs", None), dict):
        vitals = getattr(case, "vital_signs")
    else:
        vitals = clinical

    blood_pressure = _get_value(vitals, "blood_pressure", "bp") or "-"
    heart_rate = _get_value(vitals, "heart_rate", "hr")
    respiratory_rate = _get_value(vitals, "respiratory_rate", "rr")
    temperature = _get_value(vitals, "temperature", "temp")
    spo2 = _get_value(vitals, "oxygen_saturation", "spo2", "SpO2")

    hr_text = f"{heart_rate} bpm" if heart_rate is not None else "-"
    rr_text = f"{respiratory_rate} x/mnt" if respiratory_rate is not None else "-"
    temp_text = f"{temperature} °C" if temperature is not None else "-"
    spo2_text = f"{spo2}%" if spo2 is not None else "-"

    st.markdown(
        f"""<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin:0.5rem 0 1rem 0;">
<div style="background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #1976d2;border-radius:12px;padding:12px 14px;box-shadow:0 2px 6px rgba(15,23,42,0.04);">
<div style="font-size:0.78rem;color:#64748b;font-weight:600;">Blood Pressure</div>
<div style="font-size:1.15rem;color:#0f172a;font-weight:700;margin-top:2px;">{blood_pressure}</div>
</div>
<div style="background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #e53935;border-radius:12px;padding:12px 14px;box-shadow:0 2px 6px rgba(15,23,42,0.04);">
<div style="font-size:0.78rem;color:#64748b;font-weight:600;">Heart Rate</div>
<div style="font-size:1.15rem;color:#0f172a;font-weight:700;margin-top:2px;">{hr_text}</div>
</div>
<div style="background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #0288d1;border-radius:12px;padding:12px 14px;box-shadow:0 2px 6px rgba(15,23,42,0.04);">
<div style="font-size:0.78rem;color:#64748b;font-weight:600;">Respiratory Rate</div>
<div style="font-size:1.15rem;color:#0f172a;font-weight:700;margin-top:2px;">{rr_text}</div>
</div>
<div style="background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #f59e0b;border-radius:12px;padding:12px 14px;box-shadow:0 2px 6px rgba(15,23,42,0.04);">
<div style="font-size:0.78rem;color:#64748b;font-weight:600;">Temperature</div>
<div style="font-size:1.15rem;color:#0f172a;font-weight:700;margin-top:2px;">{temp_text}</div>
</div>
<div style="background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #10b981;border-radius:12px;padding:12px 14px;box-shadow:0 2px 6px rgba(15,23,42,0.04);">
<div style="font-size:0.78rem;color:#64748b;font-weight:600;">SpO₂</div>
<div style="font-size:1.15rem;color:#0f172a;font-weight:700;margin-top:2px;">{spo2_text}</div>
</div>
</div>""",
        unsafe_allow_html=True,
    )

    st.divider()

    # ======================================================
    # D1 — CLINICAL INFORMATION (WITH DISTRACTORS)
    # ======================================================

    st.subheader("🧠 D1 — Clinical Information")

    st.write(
        "Pilih **hanya** informasi klinis yang benar-benar "
        "relevan untuk memahami kondisi pasien saat ini."
    )

    information_options = [
        "Keluhan utama",
        "Riwayat kejadian",
        "Kondisi umum",
        "Vital signs",
        "Riwayat imunisasi masa kecil",
        "Golongan darah dan rhesus",
        "Riwayat alergi kosmetik",
    ]

    default_info = [
        item for item in saved_d1.get("selected_information", [])
        if item in information_options
    ]

    selected_information = st.multiselect(
        "Informasi klinis relevan",
        options=information_options,
        default=default_info,
        key=f"medical_record_selected_{case.id}",
    )

    st.markdown("### 🔎 Investigation")

    st.write(
        "Pilih pemeriksaan penunjang yang tepat dan "
        "prioritas untuk mengevaluasi keluhan jantung pasien."
    )

    base_investigations = _get_available_investigations(case)
    distractor_investigations = [
        "Foto Rontgen Pedis (Kaki)",
        "Tes Fungsi Hati (SGOT/SGPT)",
        "Audiometri Nada Murni",
        "USG Abdomen",
    ]
    investigation_options = list(
        dict.fromkeys(base_investigations + distractor_investigations)
    )

    default_inv = [
        item for item in saved_d1.get("investigation", [])
        if item in investigation_options
    ]

    investigation_answers = st.multiselect(
        "Pemeriksaan yang dipilih",
        options=investigation_options,
        default=default_inv,
        key=f"medical_record_investigation_{case.id}",
    )

    st.markdown("### 🎯 Relevant Clinical Cues")

    cue_options = []

    if isinstance(chief_complaint, list):
        for item in chief_complaint:
            cue_options.append(f"Keluhan: {item}")
    elif chief_complaint:
        cue_options.append(f"Keluhan: {chief_complaint}")

    if isinstance(general, dict):
        for key, value in general.items():
            label = str(key).replace("_", " ").title()
            cue_options.append(f"{label}: {value}")
    elif general:
        cue_options.append(f"Kondisi umum: {general}")

    if blood_pressure and blood_pressure != "-":
        cue_options.append(f"Tekanan darah: {blood_pressure}")
    if heart_rate is not None:
        cue_options.append(f"Heart rate: {heart_rate}")
    if respiratory_rate is not None:
        cue_options.append(f"Respiratory rate: {respiratory_rate}")
    if temperature is not None:
        cue_options.append(f"Temperature: {temperature}")
    if spo2 is not None:
        cue_options.append(f"SpO2: {spo2}")

    distractor_cues = [
        "Tidak ada riwayat trauma kepala",
        "Bising usus normal pada auskultasi abdomen",
        "Refleks pupil isokor (+/+)",
        "Tidak ditemukan edema pada ekstremitas atas",
    ]
    cue_options.extend(distractor_cues)
    cue_options = list(dict.fromkeys(cue_options))

    default_cues = [
        item for item in saved_d1.get("relevant_cues", [])
        if item in cue_options
    ]

    relevant_cues = st.multiselect(
        "Temuan klinis yang relevan",
        options=cue_options,
        default=default_cues,
        key=f"medical_record_relevant_cues_{case.id}",
    )

    st.divider()

    # ======================================================
    # PREVIEW
    # ======================================================

    st.subheader("📌 D1 Evidence")

    if selected_information:
        st.markdown("**Informasi yang dipilih:**")
        for item in selected_information:
            st.write(f"• {item}")
    else:
        st.caption("Belum ada informasi klinis yang dipilih.")

    if investigation_answers:
        st.markdown("**Pemeriksaan:**")
        for item in investigation_answers:
            st.write(f"• {item}")
    else:
        st.caption("Belum ada pemeriksaan yang dipilih.")

    if relevant_cues:
        st.markdown("**Clinical cues:**")
        for item in relevant_cues:
            st.write(f"• {item}")
    else:
        st.caption("Belum ada clinical cue yang dipilih.")

    # ======================================================
    # SUBMIT D1 & NAVIGATION
    # ======================================================

    if render_navigation_bar(
        prev_page=PAGE_STORY,
        prev_label="Sebelumnya",
        next_label="Lanjut ke ECG",
        key_prefix="medrec",
    ):
        d1_payload = {
            "selected_information": selected_information,
            "investigation": investigation_answers,
            "relevant_cues": relevant_cues,
        }

        set_domain_evidence("D1", d1_payload)

        session_id = st.session_state.get("session_id")
        if session_id:
            get_recorder().log_gameplay_action(
                session_id=session_id,
                stage="MEDICAL_RECORD",
                domain="D1",
                action_type="submit_clinical_information",
                payload=d1_payload,
            )

        st.session_state["medical_record_submitted"] = True
        go_to(PAGE_ECG)