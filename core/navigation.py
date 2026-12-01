"""
============================================================
Heart Detective
------------------------------------------------------------
File    : navigation.py
Author  : Heart Detective Team
Version : 2.0.0

Description
-----------
Central navigation and game session manager for
Heart Detective.

Responsibilities
----------------
- Manage page navigation
- Store selected patient
- Store selected visit
- Store selected case
- Reset current session

This module contains NO UI code.
============================================================
"""

from __future__ import annotations

import streamlit as st

# ==========================================================
# Page Constants
# ==========================================================

PAGE_START = "start"
PAGE_HOME = "home"
PAGE_STORY = "story"
PAGE_MEDICAL_RECORD = "medical_record"
PAGE_ECG = "ecg"
PAGE_DIAGNOSIS = "diagnosis"
PAGE_DECISION = "decision"
PAGE_FEEDBACK = "feedback"
PAGE_FINISH = "finish"
PAGE_EVALUATOR = "evaluator"
PAGE_AHP = "ahp"

# ==========================================================
# Session Keys
# ==========================================================

PAGE_KEY = "page"

PATIENT_KEY = "selected_patient"

VISIT_KEY = "selected_visit"

CASE_KEY = "selected_case"

# ==========================================================
# Default Values
# ==========================================================

DEFAULT_PAGE = PAGE_START

# ==========================================================
# Initialization
# ==========================================================


def initialize() -> None:
    """
    Initialize required session state.
    """

    defaults = {

        PAGE_KEY: DEFAULT_PAGE,

        PATIENT_KEY: None,

        VISIT_KEY: None,

        CASE_KEY: None,

    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value


# ==========================================================
# Navigation
# ==========================================================


def current_page() -> str:
    """
    Return current active page.
    """

    initialize()

    return st.session_state[PAGE_KEY]


def go_to(page: str) -> None:
    """
    Navigate to another page.
    """

    st.session_state[PAGE_KEY] = page

    st.rerun()


def is_page(page: str) -> bool:
    """
    Check whether current page matches.
    """

    return current_page() == page


def reset_navigation() -> None:
    """
    Return application to start page.
    """

    st.session_state[PAGE_KEY] = DEFAULT_PAGE

    st.rerun()


# ==========================================================
# Selected Patient
# ==========================================================


def set_selected_patient(
    patient_id: str,
) -> None:
    """
    Store selected patient.
    """

    st.session_state[PATIENT_KEY] = patient_id

    # A new patient invalidates the previously selected visit/case.
    st.session_state[VISIT_KEY] = None
    st.session_state[CASE_KEY] = None


def selected_patient() -> str | None:
    """
    Return selected patient id.
    """

    return st.session_state.get(
        PATIENT_KEY
    )


# ==========================================================
# Selected Visit
# ==========================================================


def set_selected_visit(
    visit_id: str,
) -> None:
    """
    Store selected visit.
    """

    st.session_state[VISIT_KEY] = visit_id


def selected_visit() -> str | None:
    """
    Return selected visit.
    """

    return st.session_state.get(
        VISIT_KEY
    )


# ==========================================================
# Selected Case
# ==========================================================


def set_selected_case(
    case_id: str,
) -> None:
    """Store selected case and clear answers from the previous case."""

    previous_case = st.session_state.get(CASE_KEY)
    st.session_state[CASE_KEY] = case_id

    if previous_case != case_id:
        keys_to_clear = [
            f"_ecg_prediction_{previous_case}" if previous_case else None,
            f"clinical_information_{previous_case}" if previous_case else None,
            f"ecg_interpretation_{previous_case}" if previous_case else None,
        ]
        for key in keys_to_clear:
            if key:
                st.session_state.pop(key, None)

        for key in (
            "ecg_examined",
            "diagnosis_answer",
            "diagnosis_reasoning",
            "submitted_diagnosis",
            "submitted_diagnosis_reasoning",
            "diagnosis_submitted",
            "clinical_decision",
            "decision_reasoning",
            "submitted_clinical_decision",
            "submitted_clinical_decision_reasoning",
            "decision_submitted",
        ):
            st.session_state.pop(key, None)


def selected_case() -> str | None:
    """
    Return selected case.
    """

    return st.session_state.get(
        CASE_KEY
    )


# ==========================================================
# Utilities
# ==========================================================


def clear_selection() -> None:
    """
    Clear current game selection.
    """

    st.session_state[PATIENT_KEY] = None

    st.session_state[VISIT_KEY] = None

    st.session_state[CASE_KEY] = None
    for key in ("assessment_result", "current_visit_score"):
        st.session_state.pop(key, None)


def reset_game() -> None:
    """
    Reset the current game session.
    """

    clear_selection()

    reset_navigation()