"""
============================================================
Heart Detective
------------------------------------------------------------
File    : diagnosis.py
Version : 2.3.0

D3 — Diagnosis
D4 — Diagnostic Reasoning

Responsibilities
----------------
- Display relevant clinical information
- Allow learner to select specific arrhythmia diagnosis
- Collect diagnostic reasoning
- Restore previous D3/D4 answers when navigating back
- Store D3/D4 evidence & record NLP raw response
- Navigate between ECG and Clinical Decision
============================================================
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from components.navigation_bar import render_navigation_bar

from core.navigation import (
    selected_patient,
    selected_visit,
    selected_case,
    set_selected_visit,
    set_selected_case,
    go_to,
    PAGE_ECG,
    PAGE_DECISION,
)

from services.patient_repository import PatientRepository
from services.case_repository import CaseRepository
from services.assessment_service import (
    initialize_assessment,
    set_domain_evidence,
)
from services.session_recorder import get_recorder


# ==========================================================
# DIAGNOSIS OPTIONS (WITH DIFFERENTIAL DISTRACTORS)
# ==========================================================

DIAGNOSIS_OPTIONS = [
    "Normal Sinus Rhythm (NSR)",
    "Sinus Tachycardia",
    "Sinus Bradycardia",
    "Sinus Arrhythmia",
    "Atrial Fibrillation (AF)",
    "Atrial Flutter",
    "Premature Atrial Contraction (PAC / AES)",
    "Supraventricular Tachycardia (SVT)",
    "Junctional Rhythm / Ekstrasistol (JES)",
    "Premature Ventricular Contraction (PVC / VES)",
    "Ventricular Tachycardia (VT)",
]


# ==========================================================
# MAIN VIEW
# ==========================================================

def show() -> None:
    """
    Display diagnosis screen.
    """

    st.title("🩺 Diagnosis")

    st.caption(
        "Tentukan diagnosis spesifik berdasarkan integrasi "
        "informasi klinis dan hasil interpretasi ECG."
    )

    st.divider()

    patient_id = selected_patient()

    if patient_id is None:
        st.error("Tidak ada pasien yang dipilih.")
        return

    patient_repo = PatientRepository(Path("data/patients"))
    patient = patient_repo.load_by_id(patient_id)

    if patient is None:
        st.error(f"Pasien '{patient_id}' tidak ditemukan.")
        return

    case_id = selected_case()

    if case_id is None:
        visit_id = selected_visit()
        visit = (
            next((item for item in patient.visits if item.id == visit_id), None)
            if visit_id
            else None
        )

        if visit is None:
            visit = patient.active_visit
            set_selected_visit(visit.id)

        case_id = visit.case_id
        set_selected_case(case_id)

    case_repo = CaseRepository(Path("cases"))
    case = case_repo.load(case_id)

    if case is None:
        st.error(f"Kasus '{case_id}' tidak ditemukan.")
        return

    assessment = initialize_assessment(case.id)
    saved_evidence = assessment.get("evidence", {})
    saved_d3 = saved_evidence.get("D3", {}).get("diagnosis")
    saved_d4 = saved_evidence.get("D4", {}).get("reasoning", "")

    # ======================================================
    # PATIENT HEADER
    # ======================================================

    st.subheader(f"👤 {patient.display_name}")
    st.write("**Tahap pemeriksaan:** Diagnosis")

    st.divider()

    # ======================================================
    # CLINICAL INFORMATION
    # ======================================================

    st.subheader("📋 Informasi Klinis")

    clinical = case.clinical or {}

    chief_complaint = clinical.get("chief_complaint", [])
    if chief_complaint:
        st.markdown("**Keluhan Utama**")
        if isinstance(chief_complaint, list):
            for item in chief_complaint:
                st.write(f"- {item}")
        else:
            st.write(f"- {chief_complaint}")

    general_observation = clinical.get("general_observation", [])
    if general_observation:
        st.markdown("**Observasi Umum**")
        if isinstance(general_observation, list):
            for item in general_observation:
                st.write(f"- {item}")
        else:
            st.write(f"- {general_observation}")

    vital_signs = clinical.get("vital_signs", {})
    if vital_signs:
        st.markdown("**Tanda Vital**")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Tekanan Darah", vital_signs.get("blood_pressure", "-"))
        with col2:
            st.metric("Heart Rate", vital_signs.get("heart_rate", "-"))
        with col3:
            st.metric("SpO₂", vital_signs.get("spo2", "-"))

    physical_exam = clinical.get("physical_exam", [])
    if physical_exam:
        st.markdown("**Pemeriksaan Fisik**")
        if isinstance(physical_exam, list):
            for item in physical_exam:
                st.write(f"- {item}")
        else:
            st.write(f"- {physical_exam}")

    st.divider()

    # ======================================================
    # D3 — DIAGNOSIS
    # ======================================================

    st.subheader("🔎 D3 — Diagnosis")

    st.info(
        "Bandingkan diagnosis banding aritmia berikut dan pilih "
        "yang paling sesuai dengan temuan klinis dan ECG pasien."
    )

    diag_idx = DIAGNOSIS_OPTIONS.index(saved_d3) if saved_d3 in DIAGNOSIS_OPTIONS else 0

    diagnosis = st.radio(
        "Diagnosis yang Anda pilih:",
        options=DIAGNOSIS_OPTIONS,
        index=diag_idx,
        key=f"diagnosis_answer_{case.id}",
    )

    st.divider()

    # ======================================================
    # D4 — DIAGNOSTIC REASONING
    # ======================================================

    st.subheader("🧠 D4 — Diagnostic Reasoning")

    st.write("Jelaskan mengapa Anda memilih diagnosis tersebut dan menyingkirkan diagnosis banding lainnya.")

    reasoning = st.text_area(
        "Alasan diagnosis",
        value=saved_d4,
        placeholder=(
            "Jelaskan hubungan antara keluhan pasien, tanda vital, "
            "temuan pemeriksaan fisik, dan karakteristik gelombang ECG "
            "(irama, gelombang P, lebar QRS) yang mendukung diagnosis Anda."
        ),
        height=180,
        key=f"diagnosis_reasoning_{case.id}",
    )

    st.caption(
        "Gunakan evidence klinis dan interpretasi ECG "
        "Anda sendiri. Hasil prediksi ML tidak ditampilkan."
    )

    st.divider()

    # ======================================================
    # EVIDENCE PREVIEW
    # ======================================================

    st.subheader("📌 Evidence Preview")

    st.markdown(f"**Diagnosis:** {diagnosis}")

    if reasoning.strip():
        st.markdown("**Diagnostic Reasoning:**")
        st.write(reasoning.strip())
    else:
        st.caption("Alasan diagnosis belum diisi.")

    # ======================================================
    # SUBMIT & NAVIGATION
    # ======================================================

    if render_navigation_bar(
        prev_page=PAGE_ECG,
        prev_label="Sebelumnya",
        next_label="Lanjut ke Decision",
        key_prefix="diagnosis",
    ):
        if not diagnosis:
            st.warning("Pilih diagnosis terlebih dahulu.")
            return

        if not reasoning.strip():
            st.warning("Tuliskan alasan diagnosis terlebih dahulu.")
            return

        clean_reasoning = reasoning.strip()

        set_domain_evidence("D3", {"diagnosis": diagnosis})
        set_domain_evidence(
            "D4",
            {
                "reasoning": clean_reasoning,
                "evidence_used": [],
            },
        )

        session_id = st.session_state.get("session_id")
        if session_id:
            recorder = get_recorder()
            recorder.log_gameplay_action(
                session_id=session_id,
                stage="DIAGNOSIS",
                domain="D3",
                action_type="submit_diagnosis",
                payload={"diagnosis": diagnosis},
            )
            resp_id = recorder.save_player_response(
                session_id=session_id,
                stage="DIAGNOSTIC_REASONING",
                domain="D4",
                raw_text=clean_reasoning,
            )
            st.session_state["d4_response_id"] = resp_id

        st.session_state["diagnosis_answer"] = diagnosis
        st.session_state["diagnosis_reasoning"] = clean_reasoning
        st.session_state["diagnosis_submitted"] = True

        go_to(PAGE_DECISION)