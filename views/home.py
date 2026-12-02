"""
============================================================
Heart Detective
------------------------------------------------------------
File    : home.py
Author  : Heart Detective Team
Version : 1.2.0

Description
-----------
Home Screen.

Displays anonymous Player ID badge and all available
patient cards in a compact 3-column grid.
============================================================
"""

from pathlib import Path

import streamlit as st

from components.patient_card import render_patient_card
from services.patient_repository import PatientRepository
from services.session_recorder import ensure_player_id, begin_case_session

from core.navigation import (
    go_to,
    set_selected_patient,
    set_selected_visit,
    set_selected_case,
    PAGE_STORY,
)


def show() -> None:
    """
    Display the Home Screen.
    """

    st.title("❤️ Heart Detective")

    st.markdown(
        """
Selamat datang **Dokter Muda** 👨‍⚕️

Pilih salah satu pasien untuk memulai pemeriksaan.
"""
    )

    player_id = ensure_player_id()
    st.info(
        f"🪪 **Kode Pemain Anda:** `{player_id}` — "
        "Simpan kode ini sebagai identitas anonim sesi percobaan Anda (tanpa login)."
    )

    st.divider()

    repository = PatientRepository(
        Path("data/patients")
    )

    patients = repository.load_all()

    if not patients:
        st.info("Belum ada data pasien.")
        return

    cols = st.columns(3, gap="medium")

    for index, patient in enumerate(patients):
        with cols[index % 3]:
            if render_patient_card(patient):
                set_selected_patient(patient.id)

                # Establish the complete gameplay context at entry.
                visit = patient.active_visit
                set_selected_visit(visit.id)
                set_selected_case(visit.case_id)

                # Start unique recording session for this encounter
                begin_case_session(visit.case_id)

                go_to(PAGE_STORY)

                