"""
============================================================
Heart Detective
------------------------------------------------------------
File    : story.py
Author  : Heart Detective Team
Version : 1.1.0

Description
-----------
Story screen for Heart Detective.
============================================================
"""

from __future__ import annotations

from pathlib import Path
import streamlit as st

from components.navigation_bar import render_navigation_bar
from components.story_section import (
    render_dialogue,
    render_header,
    render_patient,
    render_summary,
)

from core.navigation import (
    selected_patient,
    selected_visit,
    set_selected_visit,
    set_selected_case,
    PAGE_HOME,
    PAGE_MEDICAL_RECORD,
)

from services.patient_repository import PatientRepository
from services.case_repository import CaseRepository


def show() -> None:
    """
    Display the Story screen.
    """

    # ======================================================
    # Load Patient
    # ======================================================

    patient_id = selected_patient()

    if patient_id is None:
        st.error("No patient selected.")
        return

    patient_repo = PatientRepository(
        Path("data/patients")
    )

    patient = patient_repo.load_by_id(
        patient_id
    )

    # ======================================================
    # Load Visit
    # ======================================================

    visit_id = selected_visit()
    visit = next(
        (item for item in patient.visits if item.id == visit_id),
        None,
    ) if visit_id else None

    if visit is None:
        visit = patient.active_visit
        set_selected_visit(visit.id)

    # ======================================================
    # Load Case
    # ======================================================

    case_repo = CaseRepository(
        Path("cases")
    )

    set_selected_case(visit.case_id)

    case = case_repo.load(
        visit.case_id
    )

    # ======================================================
    # Render UI
    # ======================================================

    render_header(case)

    render_patient(
        patient,
        visit,
    )

    render_dialogue(case, patient)

    render_summary(case)

    # ======================================================
    # Navigation
    # ======================================================

    render_navigation_bar(
        prev_page=PAGE_HOME,
        next_page=PAGE_MEDICAL_RECORD,
        prev_label="Daftar Pasien",
        next_label="Lanjut ke Medical Record",
        key_prefix="story",
    )