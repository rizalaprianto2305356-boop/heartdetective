from __future__ import annotations

import streamlit as st

from models.patient import Patient
from models.clinical_case import ClinicalCase


# ==========================================================
# Header
# ==========================================================

def render_header() -> None:
    """
    Render page header.
    """

    st.title("📋 Medical Record")

    st.caption(
        "Review patient information before continuing to ECG analysis."
    )

    st.divider()


# ==========================================================
# Patient Information
# ==========================================================

def render_patient_information(
    patient: Patient,
) -> None:
    """
    Render patient information.
    """

    st.subheader("👤 Informasi Pasien")

    col1, col2 = st.columns(2)

    with col1:

        st.write(f"**Nama:** {patient.display_name}")

        st.write(f"**Usia:** {patient.age}")

        st.write(f"**Jenis Kelamin:** {patient.gender}")

    with col2:

        st.write(f"**Pekerjaan:** {patient.occupation}")

        st.write(f"**Kepribadian:** {patient.personality}")

    st.divider()


# ==========================================================
# Chief Complaint
# ==========================================================

def render_chief_complaint(
    case: ClinicalCase,
) -> None:
    """
    Render chief complaints.
    """

    st.subheader("❤️ Keluhan Utama")

    complaints = case.clinical.get(
        "chief_complaint",
        [],
    )

    for complaint in complaints:

        st.write(f"• {complaint}")

    st.divider()


# ==========================================================
# Medical History
# ==========================================================

def render_medical_history(
    patient: Patient,
) -> None:
    """
    Render medical history.
    """

    st.subheader("📖 Riwayat Penyakit")

    if not patient.history:

        st.info(
            "Tidak ada riwayat penyakit."
        )

    else:

        for item in patient.history:

            st.write(f"• {item}")

    st.divider()


# ==========================================================
# Vital Signs
# ==========================================================

def render_vital_signs(
    case: ClinicalCase,
) -> None:
    """
    Render vital signs.
    """

    st.subheader("🩺 Tanda Vital")

    vital = case.clinical.get(
        "vital_signs",
        {},
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Tekanan Darah",
            vital.get(
                "blood_pressure",
                "-"
            ),
        )

        st.metric(
            "Heart Rate",
            f"{vital.get('heart_rate', '-')} bpm",
        )

        st.metric(
            "Respiratory Rate",
            vital.get(
                "respiratory_rate",
                "-"
            ),
        )

    with col2:

        st.metric(
            "Temperature",
            f"{vital.get('temperature', '-')} °C",
        )

        st.metric(
            "SpO₂",
            f"{vital.get('spo2', '-')} %",
        )

    st.divider()


# ==========================================================
# Available Examination
# ==========================================================

def render_available_examinations(
    case: ClinicalCase,
) -> None:
    """
    Render available examinations.
    """

    st.subheader("🔍 Pemeriksaan Tersedia")

    exams = case.clinical.get(
        "available_examination",
        []
    )

    if not exams:

        st.info(
            "Tidak ada pemeriksaan."
        )

    else:

        for exam in exams:

            st.write(f"✅ {exam}")

    st.divider()


# ==========================================================
# Action
# ==========================================================

def render_action() -> bool:
    """
    Render navigation button.
    """

    return st.button(

        "❤️ Lihat ECG",

        use_container_width=True,
    )