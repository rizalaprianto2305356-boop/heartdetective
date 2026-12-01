"""
============================================================
Heart Detective
------------------------------------------------------------
File    : ecg_viewer.py
Version : 3.0.0

Description
-----------
Interactive medical-grade ECG visualization component
with standardized ECG paper grid (25 mm/s, 10 mm/mV).

Features
--------
- Standard ECG paper grid:
  * Small box (1 mm) = 0.04 s (horizontal), 0.1 mV (vertical)
  * Large box (5 mm) = 0.20 s (horizontal), 0.5 mV (vertical)
- Default 6-second strip view for irregular rhythm HR counting
- Adjustable time window (3 s, 6 s, 10 s) & scroll position
- ECG reference guide expander (P, PR, QRS, ST, T norms)
============================================================
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np
import streamlit as st

from models.clinical_case import ClinicalCase


def _load_signal(case: ClinicalCase) -> np.ndarray | None:
    ecg_info = case.ecg
    ecg_file = ecg_info.get("viewer_file")

    if not ecg_file:
        st.error("File ECG belum didefinisikan.")
        return None

    signal_path = Path("cases") / case.id / ecg_file

    if not signal_path.exists():
        st.error("File ECG tidak ditemukan.")
        st.code(str(signal_path))
        return None

    try:
        signal = np.load(signal_path)
    except Exception as error:
        st.error("Gagal membaca file ECG.")
        st.exception(error)
        return None

    signal = np.asarray(signal, dtype=float).flatten()

    if signal.size == 0:
        st.error("File ECG tidak berisi sinyal.")
        return None

    return signal


def render_ecg_viewer(case: ClinicalCase) -> None:
    """Render ECG strip on standardized medical ECG paper grid."""

    ecg_info = case.ecg

    if not ecg_info:
        st.error("Informasi ECG tidak tersedia.")
        return

    sampling_rate = float(ecg_info.get("sampling_rate", 360))
    signal = _load_signal(case)

    if signal is None:
        return

    # ======================================================
    # METADATA HEADER
    # ======================================================

    duration = len(signal) / sampling_rate

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Lead", ecg_info.get("lead", "Lead II"))

    with col2:
        st.metric("Kalibrasi Standar", "25 mm/s • 10 mm/mV")

    with col3:
        st.metric("Sampling Rate", f"{int(sampling_rate)} Hz")

    with col4:
        st.metric("Durasi Total", f"{duration:.1f} s")

    # ======================================================
    # REFERENCE GUIDE (EXPANDER)
    # ======================================================

    with st.expander("📐 Panduan Kalibrasi Kertas EKG & Nilai Normal", expanded=False):
        st.markdown(
            """
            **1. Ukuran Kertas EKG Standar (25 mm/detik, 10 mm/mV):**
            * **1 Kotak Kecil (KK):** Waktu = **0,04 detik** | Voltase = **0,1 mV**
            * **1 Kotak Besar (KB = 5 KK):** Waktu = **0,20 detik** | Voltase = **0,5 mV**
            * **5 Kotak Besar:** **1,00 detik** | **30 Kotak Besar:** **6,00 detik**

            **2. Nilai Normal Komponen Gelombang (Sinus Rhythm):**
            * **Irama (*Rhythm*):** Teratur (jarak puncak R–R sama)
            * **Frekuensi (*Heart Rate*):** **60 – 100 x/menit**
              *(Irama teratur: $300 \\div \\text{jumlah KB R–R}$; Irama tidak teratur: $\\text{jumlah QRS dalam 6 detik} \\times 10$)*
            * **Gelombang P:** Positif di Lead II, lebar $\\le 0,12\\text{ detik}$ ($\\le 3\\text{ KK}$), tinggi $\\le 0,3\\text{ mV}$ ($\\le 3\\text{ KK}$), selalu diikuti QRS
            * **Interval PR:** **0,12 – 0,20 detik** (3 – 5 KK)
            * **Kompleks QRS:** Sempit/normal **0,06 – 0,12 detik** (1,5 – 3 KK). Jika melebar **$> 0,12\\text{ detik}$ ($> 3\\text{ KK}$)** tanpa didahului gelombang P, curigai fokus **ventrikel (PVC/VES)**
            """
        )

    st.divider()

    # ======================================================
    # DISPLAY SETTINGS
    # ======================================================

    st.markdown("### 🔍 Amati Pola ECG")

    ctrl_col1, ctrl_col2 = st.columns([1, 2])

    with ctrl_col1:
        window_seconds = st.selectbox(
            "Panjang strip tampilan",
            options=[3, 6, 10],
            index=1,
            format_func=lambda x: f"{x} detik ({x * 5} Kotak Besar)",
            key=f"ecg_window_seconds_{case.id}",
        )

    window_samples = min(int(window_seconds * sampling_rate), len(signal))
    max_start_sample = max(0, len(signal) - window_samples)

    with ctrl_col2:
        if max_start_sample > 0:
            start_sample = st.slider(
                "Geser posisi rekaman ECG (detik)",
                min_value=0,
                max_value=max_start_sample,
                value=0,
                step=max(1, int(sampling_rate * 0.5)),
                format="Sampel %.0f",
                key=f"ecg_position_{case.id}_{window_seconds}",
            )
        else:
            start_sample = 0

    end_sample = min(start_sample + window_samples, len(signal))

    time = np.arange(start_sample, end_sample) / sampling_rate
    visible_signal = signal[start_sample:end_sample]

    start_time = start_sample / sampling_rate
    end_time = end_sample / sampling_rate

    st.caption(
        f"Menampilkan strip **{start_time:.2f} – {end_time:.2f} detik** "
        f"(1 Kotak Kecil = 0,04 s × 0,1 mV | 1 Kotak Besar = 0,20 s × 0,5 mV)"
    )

    # ======================================================
    # STANDARD MEDICAL ECG PAPER PLOT
    # ======================================================

    fig, ax = plt.subplots(figsize=(15, 4.8), dpi=130)

    # Latar kertas EKG merah muda lembut
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#fff8f8")

    # Tentukan batas sumbu X tepat kelipatan 0.20 detik
    x_min = float(time[0]) if len(time) > 0 else 0.0
    x_max = float(time[-1]) if len(time) > 1 else x_min + window_seconds

    # Tentukan batas sumbu Y selaras kelipatan 0.5 mV (1 Kotak Besar vertikal)
    sig_min = float(np.min(visible_signal))
    sig_max = float(np.max(visible_signal))
    y_min = np.floor((sig_min - 0.25) / 0.5) * 0.5
    y_max = np.ceil((sig_max + 0.25) / 0.5) * 0.5
    if y_max - y_min < 2.0:
        center = (y_max + y_min) / 2.0
        y_min = np.floor((center - 1.0) / 0.5) * 0.5
        y_max = np.ceil((center + 1.0) / 0.5) * 0.5

    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)

    # Locator Kotak Besar (Major) & Kotak Kecil (Minor)
    ax.xaxis.set_major_locator(MultipleLocator(0.20))
    ax.xaxis.set_minor_locator(MultipleLocator(0.04))
    ax.yaxis.set_major_locator(MultipleLocator(0.5))
    ax.yaxis.set_minor_locator(MultipleLocator(0.1))

    # Grid Kotak Kecil (Minor) & Kotak Besar (Major) ala kertas EKG standar
    ax.grid(which="minor", color="#f4b6b6", linestyle="-", linewidth=0.45, alpha=0.65)
    ax.grid(which="major", color="#e06666", linestyle="-", linewidth=0.95, alpha=0.80)

    # Garis sinyal EKG hitam tegas di atas grid
    ax.plot(
        time,
        visible_signal,
        color="#111827",
        linewidth=1.45,
        zorder=3,
    )

    # Rapikan bingkai & label sumbu
    for spine in ax.spines.values():
        spine.set_color("#d9534f")
        spine.set_linewidth(1.0)

    ax.tick_params(axis="both", which="major", labelsize=8.5, colors="#475569")
    ax.tick_params(axis="both", which="minor", length=0)

    ax.set_xlabel("Waktu (detik) — 1 Kotak Besar = 0,20 s | 1 Kotak Kecil = 0,04 s", fontsize=9.5, color="#1e293b", labelpad=6)
    ax.set_ylabel("Amplitudo (mV) — 1 KB = 0,5 mV", fontsize=9.5, color="#1e293b")
    ax.set_title(
        f"Rekaman EKG ({ecg_info.get('lead', 'Lead II')}) • Kecepatan 25 mm/s • Kalibrasi 10 mm/mV",
        fontsize=11,
        fontweight="bold",
        color="#0f172a",
        pad=10,
    )

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    # ======================================================
    # SIGNAL FOOTER
    # ======================================================

    st.caption(
        f"Sampel {start_sample:,} – {end_sample:,} dari {len(signal):,} sampel "
        f"({ecg_info.get('dataset', 'MIT-BIH')} • Record {ecg_info.get('record', '-')})"
    )