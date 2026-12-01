"""
============================================================
Heart Detective
------------------------------------------------------------
File    : ecg_section.py
Author  : Heart Detective Team
Version : 1.0.0

Description
-----------
Reusable UI components for the ECG Viewer.
============================================================
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from models.patient import Patient
from models.visit import Visit
from models.clinical_case import ClinicalCase


# ==========================================================
# Header
# ==========================================================

def render_header() -> None:
    """
    Render ECG Viewer header.
    """

    st.title("📈 ECG Viewer")

    st.caption(
        "Analisis sinyal elektrokardiogram pasien."
    )

    st.divider()


# ==========================================================
# Case Information
# ==========================================================

def render_case_information(
    patient: Patient,
    visit: Visit,
) -> None:
    """
    Render patient and visit information.
    """

    st.subheader("👤 Informasi Kasus")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Pasien",
            patient.display_name,
        )

    with col2:
        st.metric(
            "Visit",
            f"#{visit.visit_number}",
        )

    with col3:
        st.metric(
            "Difficulty",
            visit.difficulty,
        )

    with col4:
        st.metric(
            "Estimasi",
            f"{visit.estimated_time} menit",
        )

    st.divider()


# ==========================================================
# ECG Signal
# ==========================================================

def render_ecg_signal(
    signal: np.ndarray,
    sampling_rate: int,
) -> None:
    """
    Render ECG signal using Matplotlib.

    Parameters
    ----------
    signal:
        ECG signal as a NumPy array.

    sampling_rate:
        ECG sampling rate in Hz.
    """

    st.subheader("🫀 ECG Signal")

    if signal.size == 0:

        st.warning(
            "Sinyal ECG tidak tersedia."
        )

        return

    # ------------------------------------------------------
    # Convert signal to one-dimensional array
    # ------------------------------------------------------

    signal = np.asarray(signal).squeeze()

    if signal.ndim != 1:

        st.error(
            "Format sinyal ECG tidak valid."
        )

        return

    # ------------------------------------------------------
    # Generate time axis
    # ------------------------------------------------------

    time = (
        np.arange(len(signal))
        / sampling_rate
    )

    # ------------------------------------------------------
    # Create figure
    # ------------------------------------------------------

    figure, axis = plt.subplots(
        figsize=(12, 4)
    )

    axis.plot(
        time,
        signal,
        linewidth=1,
    )

    axis.set_xlabel(
        "Waktu (detik)"
    )

    axis.set_ylabel(
        "Amplitude"
    )

    axis.set_title(
        "ECG Signal"
    )

    axis.grid(
        True,
        alpha=0.3,
    )

    figure.tight_layout()

    st.pyplot(
        figure,
        use_container_width=True,
    )

    plt.close(figure)

    st.caption(
        f"Durasi sinyal: "
        f"{len(signal) / sampling_rate:.2f} detik"
    )

    st.divider()


# ==========================================================
# Dataset Information
# ==========================================================

def render_dataset_information(
    case: ClinicalCase,
) -> None:
    """
    Render ECG dataset metadata.
    """

    st.subheader("📊 ECG Metadata")

    ecg = case.ecg

    dataset = ecg.get(
        "dataset",
        "-",
    )

    record = ecg.get(
        "record",
        "-",
    )

    beat_index = ecg.get(
        "annotation_index",
        ecg.get("beat_index", "-"),
    )

    sampling_rate = ecg.get(
        "sampling_rate",
        "-",
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Dataset",
            dataset,
        )

    with col2:

        st.metric(
            "Record",
            record,
        )

    with col3:

        st.metric(
            "Beat Index",
            beat_index,
        )

    with col4:

        st.metric(
            "Sampling Rate",
            f"{sampling_rate} Hz",
        )

    st.divider()


# ==========================================================
# Action
# ==========================================================

def render_action() -> bool:
    """
    Render ECG analysis action.

    Returns
    -------
    bool
        True when the user clicks the analysis button.
    """

    return st.button(
        "🧠 Analisis ECG",
        use_container_width=True,
    )