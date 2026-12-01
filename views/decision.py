"""
============================================================
Heart Detective
------------------------------------------------------------
File    : decision.py
Version : 2.4.0

D5 — Clinical Decision
D6 — Decision Reasoning

Responsibilities
----------------
- Display learner's diagnosis
- Present medical clinical decision options with distractors
- Collect D5 clinical decision & D6 decision reasoning
- Restore previous D5/D6 answers when navigating back
- Store D5/D6 evidence & record NLP raw response
- Navigate between Diagnosis and Feedback
============================================================
"""

from __future__ import annotations

import streamlit as st

from components.navigation_bar import render_navigation_bar

from core.navigation import (
    go_to,
    PAGE_DIAGNOSIS,
    PAGE_FEEDBACK,
    selected_case,
)

from services.assessment_service import (
    initialize_assessment,
    set_domain_evidence,
)

from services.session_recorder import get_recorder


# ==========================================================
# CLINICAL DECISION OPTIONS (MEDICAL POV + DISTRACTORS)
# ==========================================================

DECISION_OPTIONS = [
    "Observasi & edukasi gaya hidup (tanpa terapi farmakologis segera)",
    "Evaluasi faktor pencetus (kafein, stres, elektrolit) & pemantauan rawat jalan",
    "Pemberian terapi antiaritmia / beta-blocker & pemeriksaan ekokardiografi",
    "Rujuk ke Dokter Spesialis Jantung (Sp.JP) untuk evaluasi Holter monitoring",
    "Tatalaksana emergensi / protokol ACLS & kardioversi/defibrilasi segera",
    "Pemberian antibiotik spektrum luas & antipiretik empiris",
]


# ==========================================================
# MAIN VIEW
# ==========================================================

def show() -> None:
    """
    Display Clinical Decision screen.
    """

    case_id = selected_case()

    if case_id is None:
        st.error("Kasus belum dipilih.")
        return

    assessment = initialize_assessment(case_id)
    saved_evidence = assessment.get("evidence", {})
    saved_d5 = saved_evidence.get("D5", {}).get("decision")
    saved_d6 = saved_evidence.get("D6", {}).get("reasoning", "")

    # ======================================================
    # HEADER
    # ======================================================

    st.title("⚕️ Clinical Decision")

    st.caption(
        "Tentukan keputusan klinis yang tepat dan aman sesuai "
        "diagnosis, stabilitas hemodinamik, serta temuan pemeriksaan."
    )

    st.divider()

    # ======================================================
    # CHECK DIAGNOSIS
    # ======================================================

    diagnosis = (
        st.session_state.get("diagnosis_answer")
        or saved_evidence.get("D3", {}).get("diagnosis")
    )

    if not diagnosis:
        st.warning("Diagnosis belum ditentukan.")
        return

    st.subheader("🔎 Diagnosis Anda")
    st.info(diagnosis)

    st.divider()

    # ======================================================
    # D5 — CLINICAL DECISION
    # ======================================================

    st.subheader("⚕️ D5 — Clinical Decision")

    st.write(
        "Berdasarkan diagnosis, status hemodinamik pasien, dan hasil "
        "pemeriksaan ECG, rencana tatalaksana klinis mana yang paling tepat?"
    )

    dec_idx = DECISION_OPTIONS.index(saved_d5) if saved_d5 in DECISION_OPTIONS else 0

    decision = st.radio(
        "Keputusan klinis Anda:",
        options=DECISION_OPTIONS,
        index=dec_idx,
        key=f"clinical_decision_{case_id}",
    )

    st.divider()

    # ======================================================
    # D6 — DECISION REASONING
    # ======================================================

    st.subheader("🧠 D6 — Decision Reasoning")

    st.write("Jelaskan alasan medis di balik pemilihan keputusan klinis tersebut.")

    decision_reasoning = st.text_area(
        "Alasan keputusan klinis",
        value=saved_d6,
        placeholder=(
            "Jelaskan pertimbangan klinis Anda berdasarkan diagnosis, "
            "stabilitas tanda vital, risiko komplikasi aritmia, "
            "dan rasionalitas tindakan/rujukan yang dipilih."
        ),
        height=180,
        key=f"decision_reasoning_{case_id}",
    )

    st.caption("Gunakan temuan kasus dan status hemodinamik pasien sebagai dasar alasan Anda.")

    st.divider()

    # ======================================================
    # EVIDENCE PREVIEW
    # ======================================================

    st.subheader("📌 Evidence Preview")

    st.markdown(f"**Clinical Decision:** {decision}")

    if decision_reasoning.strip():
        st.markdown("**Decision Reasoning:**")
        st.write(decision_reasoning.strip())
    else:
        st.caption("Alasan keputusan belum diisi.")

    # ======================================================
    # SUBMIT & NAVIGATION
    # ======================================================

    if render_navigation_bar(
        prev_page=PAGE_DIAGNOSIS,
        prev_label="Sebelumnya",
        next_label="Lanjut ke Feedback",
        key_prefix="decision",
    ):
        if not decision:
            st.warning("Silakan pilih keputusan klinis.")
            return

        if not decision_reasoning.strip():
            st.warning("Silakan masukkan alasan keputusan Anda.")
            return

        clean_reasoning = decision_reasoning.strip()

        set_domain_evidence("D5", {"decision": decision})
        set_domain_evidence("D6", {"reasoning": clean_reasoning})

        session_id = st.session_state.get("session_id")
        if session_id:
            recorder = get_recorder()
            recorder.log_gameplay_action(
                session_id=session_id,
                stage="CLINICAL_DECISION",
                domain="D5",
                action_type="submit_clinical_decision",
                payload={"decision": decision},
            )
            resp_id = recorder.save_player_response(
                session_id=session_id,
                stage="DECISION_REASONING",
                domain="D6",
                raw_text=clean_reasoning,
            )
            st.session_state["d6_response_id"] = resp_id

        st.session_state["decision_submitted"] = True
        go_to(PAGE_FEEDBACK)