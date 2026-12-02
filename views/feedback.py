"""
============================================================
Heart Detective
------------------------------------------------------------
File    : feedback.py
Version : 4.2.0

Description
-----------
Automated Feedback and Assessment review screen.
Synchronizes D1-D6 evidence from session_state safely,
runs AssessmentEngine (Rule-Based + Hybrid NLP), applies
persisted AHP weights, and displays personalized AI Mentor
advice powered by the Gemini API.
============================================================
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import streamlit as st

from components.navigation_bar import render_navigation_bar

from core.navigation import (
    selected_case,
    selected_patient,
    go_to,
    PAGE_DECISION,
    PAGE_EVALUATOR,
    PAGE_FINISH,
)

from services.patient_repository import PatientRepository
from services.case_repository import CaseRepository
from services.assessment_engine import AssessmentEngine
from services.assessment_service import (
    initialize_assessment,
    save_assessment_to_session,
)
from services.scoring_service import calculate_assessment_score
from services.feedback_service import build_feedback_summary
from services.gemini_feedback_service import generate_gemini_feedback


# ==========================================================
# DOMAIN NAMES
# ==========================================================

DOMAIN_NAMES = {
    "D1": "Clinical Information",
    "D2": "Diagnostic Test Interpretation",
    "D3": "Diagnosis",
    "D4": "Diagnostic Reasoning",
    "D5": "Clinical Decision",
    "D6": "Decision Reasoning",
}


# ==========================================================
# HELPER
# ==========================================================

def _get_patient() -> Any:
    """Load selected patient."""

    patient_id = selected_patient()
    if patient_id is None:
        return None

    repository = PatientRepository(Path("data/patients"))
    return repository.load_by_id(patient_id)


def _get_case() -> Any:
    """Load selected clinical case."""

    case_id = selected_case()
    if case_id is None:
        return None

    repository = CaseRepository(Path("cases"))
    return repository.load(case_id)


def _pick_first_non_empty(*values: Any, default: Any = None) -> Any:
    for val in values:
        if val is not None and val != "" and val != []:
            return val
    return default


def _run_automated_evaluation(case: Any, assessment_result: dict[str, Any]) -> dict[str, Any]:
    """
    Evaluate learner evidence automatically via AssessmentEngine
    (Rule-Based + Hybrid NLP) and compute weighted AHP composite score.
    """
    cid = case.id
    ev = assessment_result.setdefault("evidence", {})

    # --- Sinkronkan D1 ---
    d1_existing = ev.get("D1", {}) or {}
    d1_sel = _pick_first_non_empty(
        st.session_state.get(f"medical_record_selected_{cid}"),
        st.session_state.get("medical_record_selected"),
        d1_existing.get("selected_information"),
        default=[],
    )
    d1_inv = _pick_first_non_empty(
        st.session_state.get(f"medical_record_investigation_{cid}"),
        st.session_state.get("medical_record_investigation"),
        d1_existing.get("investigation"),
        default=[],
    )
    d1_cues = _pick_first_non_empty(
        st.session_state.get(f"medical_record_relevant_cues_{cid}"),
        st.session_state.get("medical_record_relevant_cues"),
        d1_existing.get("relevant_cues"),
        default=[],
    )
    ev["D1"] = {
        "selected_information": d1_sel,
        "investigation": d1_inv,
        "relevant_cues": d1_cues,
    }

    # --- Sinkronkan D2 ---
    d2_existing = ev.get("D2", {}) or {}
    ev["D2"] = {
        "rhythm": _pick_first_non_empty(
            st.session_state.get(f"ecg_rhythm_{cid}"),
            st.session_state.get("ecg_rhythm"),
            d2_existing.get("rhythm"),
        ),
        "p_wave": _pick_first_non_empty(
            st.session_state.get(f"ecg_p_wave_{cid}"),
            st.session_state.get("ecg_p_wave"),
            d2_existing.get("p_wave"),
        ),
        "qrs": _pick_first_non_empty(
            st.session_state.get(f"ecg_qrs_{cid}"),
            st.session_state.get("ecg_qrs"),
            d2_existing.get("qrs"),
        ),
        "premature_beat": _pick_first_non_empty(
            st.session_state.get(f"ecg_premature_beat_{cid}"),
            st.session_state.get("ecg_premature_beat"),
            d2_existing.get("premature_beat"),
        ),
        "overall_interpretation": _pick_first_non_empty(
            st.session_state.get(f"ecg_interpretation_{cid}"),
            st.session_state.get("ecg_interpretation"),
            d2_existing.get("overall_interpretation"),
        ),
        "notes": _pick_first_non_empty(
            st.session_state.get(f"ecg_notes_{cid}"),
            st.session_state.get("ecg_notes"),
            d2_existing.get("notes"),
            default="",
        ),
    }

    # --- Sinkronkan D3 ---
    d3_existing = ev.get("D3", {}) or {}
    ev["D3"] = {
        "diagnosis": _pick_first_non_empty(
            st.session_state.get(f"diagnosis_answer_{cid}"),
            st.session_state.get("diagnosis_answer"),
            d3_existing.get("diagnosis"),
        ),
    }

    # --- Sinkronkan D4 ---
    d4_existing = ev.get("D4", {}) or {}
    ev["D4"] = {
        "reasoning": _pick_first_non_empty(
            st.session_state.get(f"diagnosis_reasoning_{cid}"),
            st.session_state.get("diagnosis_reasoning"),
            d4_existing.get("reasoning"),
            default="",
        ),
        "evidence_used": _pick_first_non_empty(
            st.session_state.get(f"diagnostic_evidence_used_{cid}"),
            st.session_state.get("diagnostic_evidence_used"),
            d4_existing.get("evidence_used"),
            default=[],
        ),
    }

    # --- Sinkronkan D5 ---
    d5_existing = ev.get("D5", {}) or {}
    ev["D5"] = {
        "decision": _pick_first_non_empty(
            st.session_state.get(f"clinical_decision_{cid}"),
            st.session_state.get(f"decision_answer_{cid}"),
            st.session_state.get("clinical_decision"),
            d5_existing.get("decision"),
        ),
    }

    # --- Sinkronkan D6 ---
    d6_existing = ev.get("D6", {}) or {}
    ev["D6"] = {
        "reasoning": _pick_first_non_empty(
            st.session_state.get(f"decision_reasoning_{cid}"),
            st.session_state.get("decision_reasoning"),
            d6_existing.get("reasoning"),
            default="",
        ),
    }

    combined_d1 = list(dict.fromkeys((d1_sel or []) + (d1_inv or []) + (d1_cues or [])))

    answers = {
        "clinical_information": combined_d1,
        "ecg_interpretation": ev["D2"],
        "diagnosis": ev["D3"].get("diagnosis"),
        "diagnosis_reasoning": ev["D4"].get("reasoning", ""),
        "clinical_decision": ev["D5"].get("decision"),
        "decision_reasoning": ev["D6"].get("reasoning", ""),
    }

    engine = AssessmentEngine()
    eval_output = engine.evaluate(case, answers)

    domain_notes: dict[str, str] = {}
    for item in eval_output.get("domains", []):
        dom = item["domain"]
        raw_score = item.get("score")
        if raw_score is not None:
            assessment_result["scores"][dom] = int(round(float(raw_score)))
        else:
            assessment_result["scores"][dom] = None
        domain_notes[dom] = item.get("note", "")

    assessment_result["engine_notes"] = domain_notes

    assessment_result = calculate_assessment_score(assessment_result)
    save_assessment_to_session(st.session_state, assessment_result)

    return assessment_result


def _display_d1(evidence: dict[str, Any]) -> None:
    selected_information = evidence.get("selected_information", [])
    investigation = evidence.get("investigation", [])
    relevant_cues = evidence.get("relevant_cues", [])

    found = False

    if selected_information:
        found = True
        st.markdown("**Informasi klinis yang dipilih**")
        for item in selected_information:
            st.write(f"• {item}")

    if investigation:
        found = True
        st.markdown("**Investigation**")
        for item in investigation:
            st.write(f"• {item}")

    if relevant_cues:
        found = True
        st.markdown("**Relevant Cues**")
        for item in relevant_cues:
            st.write(f"• {item}")

    if not found:
        st.caption("Belum ada evidence D1 yang tercatat.")


def _display_d2(evidence: dict[str, Any]) -> None:
    fields = {
        "Rhythm": "rhythm",
        "P Wave": "p_wave",
        "QRS": "qrs",
        "Premature Beat": "premature_beat",
        "Overall Interpretation": "overall_interpretation",
        "Catatan Interpretasi": "notes",
    }

    found = False

    for label, key in fields.items():
        value = evidence.get(key)
        if value is not None and value != "":
            found = True
            st.markdown(f"**{label}**")
            st.write(value)

    if not found:
        st.caption("Belum ada interpretasi ECG yang tercatat.")


def _display_d3(evidence: dict[str, Any]) -> None:
    diagnosis = evidence.get("diagnosis")
    if diagnosis:
        st.info(diagnosis)
    else:
        st.caption("Diagnosis belum tercatat.")


def _display_d4(evidence: dict[str, Any]) -> None:
    reasoning = evidence.get("reasoning", "")
    evidence_used = evidence.get("evidence_used", [])

    if reasoning:
        st.markdown("**Alasan diagnosis**")
        st.write(reasoning)

    if evidence_used:
        st.markdown("**Evidence yang digunakan**")
        for item in evidence_used:
            st.write(f"• {item}")

    if not reasoning and not evidence_used:
        st.caption("Belum ada reasoning D4 yang tercatat.")


def _display_d5(evidence: dict[str, Any]) -> None:
    decision = evidence.get("decision")
    if decision:
        st.info(decision)
    else:
        st.caption("Keputusan klinis belum tercatat.")


def _display_d6(evidence: dict[str, Any]) -> None:
    reasoning = evidence.get("reasoning", "")
    if reasoning:
        st.markdown("**Alasan keputusan**")
        st.write(reasoning)
    else:
        st.caption("Belum ada reasoning D6 yang tercatat.")


def _display_domain_evidence(domain: str, evidence: dict[str, Any]) -> None:
    if domain == "D1":
        _display_d1(evidence)
    elif domain == "D2":
        _display_d2(evidence)
    elif domain == "D3":
        _display_d3(evidence)
    elif domain == "D4":
        _display_d4(evidence)
    elif domain == "D5":
        _display_d5(evidence)
    elif domain == "D6":
        _display_d6(evidence)


def _display_scores(feedback_summary: dict[str, Any], weights: dict[str, Any] | None = None) -> None:
    st.subheader("📊 Hasil Penilaian Otomatis (D1–D6)")

    domains = feedback_summary.get("domains", {})
    columns = st.columns(3)

    for index, domain in enumerate(DOMAIN_NAMES):
        domain_feedback = domains.get(domain, {})
        score = domain_feedback.get("score")
        w_val = weights.get(domain) if isinstance(weights, dict) else None
        weight_label = f" (Bobot AHP: {w_val * 100:.1f}%)" if isinstance(w_val, (int, float)) else ""

        with columns[index % 3]:
            if score is None:
                st.metric(f"{domain}{weight_label}", "- / 4")
            else:
                st.metric(f"{domain}{weight_label}", f"{score} / 4")


def _display_final_score(feedback_summary: dict[str, Any]) -> None:
    st.subheader("🎯 Nilai Akhir")

    final_score = feedback_summary.get("final_score")

    if final_score is None:
        st.warning(
            "Bobot AHP belum dikonfigurasi oleh validator sehingga nilai akhir komposit belum dapat dihitung."
        )
        if st.button("⚙️ Konfigurasi Bobot AHP (Validator)", use_container_width=True):
            go_to(PAGE_EVALUATOR)
        return

    st.metric("Composite Score (Berbobot AHP)", f"{final_score:.2f} / 100")


def _display_gemini_mentor(case: Any, assessment_result: dict[str, Any]) -> None:
    st.subheader("🤖 Saran Pembimbing Klinis AI (Gemini)")

    col_info, col_btn = st.columns([4, 1])
    with col_info:
        st.caption("Analisis personal berdasarkan kombinasi jawaban D1–D6 dan kunci referensi kasus.")
    with col_btn:
        refresh = st.button("🔄 Muat Ulang", key=f"refresh_gemini_{case.id}", use_container_width=True)

    with st.spinner("Menyusun saran pembelajaran dari AI Mentor..."):
        gemini_res = generate_gemini_feedback(case, assessment_result, force_refresh=refresh)

    status = gemini_res.get("status")
    content = gemini_res.get("content", "")

    if status == "ok":
        with st.container(border=True):
            st.markdown(content)
        assessment_result["gemini_feedback"] = content
        save_assessment_to_session(st.session_state, assessment_result)
    elif status == "unavailable":
        st.info(content)
    else:
        st.warning(content)


def _display_feedback(feedback_summary: dict[str, Any], engine_notes: dict[str, str]) -> None:
    st.subheader("💡 Feedback Clinical Reasoning")

    domains = feedback_summary.get("domains", {})

    for domain, name in DOMAIN_NAMES.items():
        feedback = domains.get(domain, {})
        score = feedback.get("score")
        label = feedback.get("label", "Belum Dinilai")
        message = feedback.get("message", "")
        rubric = feedback.get("rubric")
        detail_note = engine_notes.get(domain, "")

        st.markdown(f"### {domain} — {name}")

        if score is None:
            st.info("Domain belum memiliki data penilaian.")
        else:
            st.markdown(f"**{label} — {score}/4**")
            st.write(message)
            if detail_note:
                st.caption(f"Analisis Sistem: {detail_note}")

            if rubric:
                with st.expander("Lihat deskripsi rubric"):
                    st.write(rubric)

        st.divider()


# ==========================================================
# MAIN VIEW
# ==========================================================

def show() -> None:
    """
    Display Automated Feedback & Assessment screen.
    """

    st.title("📋 Feedback & Assessment")

    st.caption(
        "Hasil penilaian otomatis berdasarkan rubrik klinis, "
        "model Hybrid NLP, pembobotan AHP tervalidasi, serta saran Gemini AI."
    )

    player_id = st.session_state.get("player_id")
    session_id = st.session_state.get("session_id")
    if player_id or session_id:
        st.caption(f"🪪 Player ID: `{player_id or '-'}` • Session ID: `{session_id or '-'}`")

    st.divider()

    patient = _get_patient()
    if patient is None:
        st.error("Data pasien tidak ditemukan.")
        return

    case = _get_case()
    if case is None:
        st.error("Data kasus tidak ditemukan.")
        return

    assessment_result = initialize_assessment(case.id)
    assessment_result = _run_automated_evaluation(case, assessment_result)

    st.subheader(f"👤 {patient.display_name}")

    try:
        visit = patient.active_visit
        st.caption(f"Visit {visit.visit_number} • {visit.title}")
    except Exception:
        st.caption(f"Case: {case.id}")

    st.divider()

    st.subheader("🧾 Ringkasan Jawaban")

    evidence = assessment_result.get("evidence", {})

    for domain, name in DOMAIN_NAMES.items():
        with st.expander(f"{domain} — {name}", expanded=False):
            _display_domain_evidence(domain, evidence.get(domain, {}))

    st.divider()

    feedback_summary = build_feedback_summary(assessment_result)

    _display_scores(feedback_summary, assessment_result.get("weights"))

    st.divider()

    _display_final_score(feedback_summary)

    st.divider()

    _display_gemini_mentor(case, assessment_result)

    st.divider()

    _display_feedback(feedback_summary, assessment_result.get("engine_notes", {}))

    # ======================================================
    # NAVIGATION
    # ======================================================

    render_navigation_bar(
        prev_page=PAGE_DECISION,
        next_page=PAGE_FINISH,
        prev_label="Sebelumnya",
        next_label="✅ Selesai & Kembali ke Daftar Pasien",
        key_prefix="feedback",
    )