"""
============================================================
Heart Detective
------------------------------------------------------------
File    : evaluator.py
Version : 1.0.0

Description
-----------
Evaluator screen for D1-D6 clinical reasoning assessment.

Responsibilities
----------------
- Display learner evidence
- Allow evaluator to assign scores 0-4
- Store domain scores
- Calculate assessment score when AHP weights exist

Important
---------
This screen is intended for evaluator/prototype use.

Scores are assigned using the validated rubric.
============================================================
"""

from __future__ import annotations

from typing import Any

import streamlit as st

from core.navigation import (
    go_to,
    PAGE_FEEDBACK,
)

from services.assessment_service import (
    get_assessment_from_session,
)

from services.scoring_service import (
    DOMAIN_KEYS,
    RUBRIC,
    set_domain_score,
)

from services.evaluator_service import (
    get_domain_evidence,
)

from services.feedback_service import (
    calculate_feedback_result,
)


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
# SCORE OPTIONS
# ==========================================================

SCORE_OPTIONS = [
    0,
    1,
    2,
    3,
    4,
]


# ==========================================================
# HELPER
# ==========================================================

def _get_assessment() -> dict[str, Any] | None:
    """
    Retrieve current assessment from session.
    """

    return get_assessment_from_session(
        st.session_state
    )


# ==========================================================
# DISPLAY EVIDENCE
# ==========================================================

def _display_evidence(
    domain: str,
    evidence: dict[str, Any],
) -> None:
    """
    Display evidence for evaluator.
    """

    if not evidence:

        st.caption(
            "Tidak ada evidence yang tercatat."
        )

        return

    if domain == "D1":

        selected_information = evidence.get(
            "selected_information",
            [],
        )

        investigation = evidence.get(
            "investigation",
            [],
        )

        relevant_cues = evidence.get(
            "relevant_cues",
            [],
        )

        if selected_information:

            st.markdown(
                "**Informasi klinis yang dipilih**"
            )

            for item in selected_information:

                st.write(
                    f"• {item}"
                )

        if investigation:

            st.markdown(
                "**Investigation**"
            )

            for item in investigation:

                st.write(
                    f"• {item}"
                )

        if relevant_cues:

            st.markdown(
                "**Relevant Cues**"
            )

            for item in relevant_cues:

                st.write(
                    f"• {item}"
                )

    elif domain == "D2":

        fields = {
            "Rhythm": "rhythm",
            "P Wave": "p_wave",
            "QRS": "qrs",
            "Premature Beat": "premature_beat",
            "Overall Interpretation": (
                "overall_interpretation"
            ),
        }

        for label, key in fields.items():

            value = evidence.get(
                key
            )

            if value is not None and value != "":

                st.markdown(
                    f"**{label}**"
                )

                st.write(
                    value
                )

    elif domain == "D3":

        diagnosis = evidence.get(
            "diagnosis"
        )

        if diagnosis:

            st.info(
                diagnosis
            )

    elif domain == "D4":

        reasoning = evidence.get(
            "reasoning",
            "",
        )

        if reasoning:

            st.markdown(
                "**Diagnostic Reasoning**"
            )

            st.write(
                reasoning
            )

        evidence_used = evidence.get(
            "evidence_used",
            [],
        )

        if evidence_used:

            st.markdown(
                "**Evidence Used**"
            )

            for item in evidence_used:

                st.write(
                    f"• {item}"
                )

    elif domain == "D5":

        decision = evidence.get(
            "decision"
        )

        if decision:

            st.info(
                decision
            )

    elif domain == "D6":

        reasoning = evidence.get(
            "reasoning",
            "",
        )

        if reasoning:

            st.markdown(
                "**Decision Reasoning**"
            )

            st.write(
                reasoning
            )


# ==========================================================
# RUBRIC DISPLAY
# ==========================================================

def _display_rubric(
    domain: str,
) -> None:
    """
    Display 0-4 rubric for evaluator.
    """

    with st.expander(
        "📖 Lihat Rubric 0–4"
    ):

        for score in SCORE_OPTIONS:

            st.markdown(
                f"**{score} —** {RUBRIC[domain][score]}"
            )


# ==========================================================
# DOMAIN EVALUATION
# ==========================================================

def _evaluate_domain(
    assessment_result: dict[str, Any],
    domain: str,
) -> None:
    """
    Display evidence, rubric, and score selector.
    """

    domain_name = DOMAIN_NAMES[domain]

    st.subheader(
        f"{domain} — {domain_name}"
    )

    # ------------------------------------------------------
    # Evidence
    # ------------------------------------------------------

    st.markdown(
        "### Evidence Learner"
    )

    evidence = get_domain_evidence(
        assessment_result,
        domain,
    )

    _display_evidence(
        domain,
        evidence,
    )

    st.divider()

    # ------------------------------------------------------
    # Rubric
    # ------------------------------------------------------

    _display_rubric(
        domain
    )

    # ------------------------------------------------------
    # Current score
    # ------------------------------------------------------

    current_score = assessment_result.get(
        "scores",
        {},
    ).get(
        domain
    )

    score_index = (
        SCORE_OPTIONS.index(current_score)
        if current_score in SCORE_OPTIONS
        else 0
    )

    selected_score = st.selectbox(
        f"Skor {domain}",
        SCORE_OPTIONS,
        index=score_index,
        key=f"evaluator_score_{domain}",
    )

    # ------------------------------------------------------
    # Save selected score
    # ------------------------------------------------------

    set_domain_score(
        assessment_result,
        domain,
        selected_score,
    )


# ==========================================================
# MAIN VIEW
# ==========================================================

def show() -> None:
    """
    Display evaluator screen.
    """

    st.title(
        "🧑‍⚕️ Evaluator — Clinical Reasoning"
    )

    st.caption(
        "Penilaian D1–D6 berdasarkan evidence "
        "learner dan rubric clinical reasoning."
    )

    st.divider()

    # ======================================================
    # GET ASSESSMENT
    # ======================================================

    assessment_result = _get_assessment()

    if assessment_result is None:

        st.warning(
            "Belum ada assessment yang tersedia."
        )

        st.info(
            "Selesaikan gameplay terlebih dahulu "
            "sampai halaman feedback."
        )

        return

    # ======================================================
    # CASE INFO
    # ======================================================

    st.markdown(
        f"**Case ID:** {assessment_result.get('case_id', '-')}"
    )

    st.divider()

    # ======================================================
    # EVALUATION
    # ======================================================

    for index, domain in enumerate(
        DOMAIN_KEYS
    ):

        _evaluate_domain(
            assessment_result,
            domain,
        )

        if index < len(DOMAIN_KEYS) - 1:

            st.divider()

    st.divider()

    # ======================================================
    # SAVE & CALCULATE
    # ======================================================

    if st.button(
        "💾 Simpan Penilaian",
        width="stretch",
        type="primary",
    ):

        # --------------------------------------------------
        # Calculate score
        # --------------------------------------------------

        assessment_result = calculate_feedback_result(
            assessment_result
        )

        # --------------------------------------------------
        # Save assessment
        # --------------------------------------------------

        st.session_state[
            "assessment_result"
        ] = assessment_result

        st.success(
            "Penilaian D1–D6 berhasil disimpan."
        )

        # --------------------------------------------------
        # Display score status
        # --------------------------------------------------

        final_score = assessment_result.get(
            "final_score"
        )

        if final_score is None:

            st.info(
                "Skor domain sudah tersimpan. "
                "Nilai akhir belum dihitung karena "
                "bobot AHP belum tersedia."
            )

        else:

            st.success(
                f"Final Score: {final_score:.2f} / 100"
            )

    st.divider()

    # ======================================================
    # CURRENT SCORE SUMMARY
    # ======================================================

    st.subheader(
        "📊 Current Evaluation"
    )

    scores = assessment_result.get(
        "scores",
        {},
    )

    columns = st.columns(3)

    for index, domain in enumerate(
        DOMAIN_KEYS
    ):

        score = scores.get(
            domain
        )

        with columns[index % 3]:

            st.metric(
                domain,
                (
                    f"{score} / 4"
                    if score is not None
                    else "-"
                ),
            )

    # ============================================================
    # AHP
    # ============================================================

    st.divider()

    st.subheader("⚖️ AHP")

    st.caption(
        "Penentuan bobot relatif D1–D6 berdasarkan "
        "pairwise comparison expert."
    )

    if st.button(
        "⚖️ Buka AHP",
        use_container_width=True,
    ):
        from core.navigation import PAGE_AHP

        go_to(PAGE_AHP)

        st.divider()

    # ======================================================
    # GO TO FEEDBACK
    # ======================================================

    if st.button(
        "➡️ Lihat Feedback",
        width="stretch",
    ):
        
        go_to(
            PAGE_FEEDBACK
        )