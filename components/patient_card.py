"""
============================================================
Heart Detective
------------------------------------------------------------
File    : patient_card.py
Author  : Heart Detective Team
Version : 2.1.0

Description
-----------
Compact & informative Patient Card component.
Preserves all clinical details, visit timeline pills,
learning goals, and progress indicators in a clean card.
============================================================
"""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

from models.patient import Patient


# ==========================================================
# Internal Helpers
# ==========================================================

def _get_avatar_base64(avatar_path: Path) -> str:
    """Konversi file avatar pasien ke base64 untuk crop bust-up yang rapi."""
    try:
        if avatar_path.exists():
            with open(avatar_path, "rb") as f:
                return base64.b64encode(f.read()).decode()
    except OSError:
        pass
    return ""


def _build_visit_pills_html(patient: Patient) -> str:
    """
    Membuat indikator horizontal untuk setiap visit (V1, V2, V3)
    berdasarkan status completed, active, dan unlocked.
    """
    active_visit = patient.active_visit
    pills: list[str] = []

    for v in patient.visits:
        if v.completed:
            bg, border, color, icon = "#E8F5E9", "#43A047", "#2E7D32", "✅"
        elif v.visit_number == active_visit.visit_number or v.unlocked:
            bg, border, color, icon = "#E3F2FD", "#1976D2", "#1565C0", "🩺"
        else:
            bg, border, color, icon = "#F1F5F9", "#CBD5E1", "#64748B", "🔒"

        pills.append(
            f'<span style="flex:1; text-align:center; background:{bg}; border:1px solid {border}; '
            f'color:{color}; font-size:11px; font-weight:600; padding:3px 6px; border-radius:8px;">'
            f'{icon} V{v.visit_number}</span>'
        )

    return f'<div style="display:flex; gap:6px; margin-top:6px;">{"".join(pills)}</div>'


# ==========================================================
# Public API
# ==========================================================

def render_patient_card(
    patient: Patient,
) -> bool:
    """
    Render one compact patient card.

    Returns
    -------
    bool
        True if the player presses 'Mulai Pemeriksaan'.
    """
    visit = patient.active_visit
    avatar_b64 = _get_avatar_base64(patient.avatar_path)

    # Potongan bust-up (kepala-dada) agar foto full-body tidak membuat kartu terlalu panjang
    if avatar_b64:
        avatar_html = (
            f'<div style="width:72px; height:72px; border-radius:14px; overflow:hidden; flex-shrink:0; '
            f'background:linear-gradient(180deg, #E2E8F0 0%, #F8FAFC 100%); border:1px solid #E5E7EB; '
            f'display:flex; justify-content:center; align-items:flex-start; padding-top:4px;">'
            f'<img src="data:image/png;base64,{avatar_b64}" '
            f'style="height:145px; width:auto; object-fit:cover; object-position:top center;">'
            f'</div>'
        )
    else:
        avatar_html = (
            '<div style="width:72px; height:72px; border-radius:14px; background:#F1F5F9; '
            'display:flex; justify-content:center; align-items:center; font-size:32px; flex-shrink:0;">👤</div>'
        )

    # Ringkasan Riwayat & Learning Goals (compact bullet)
    history_text = " • ".join(patient.history) if patient.history else "-"
    goals_html = "".join(
        f'<li style="margin:0 0 2px 0; font-size:12.5px; color:#37474F; line-height:1.35;">{goal}</li>'
        for goal in visit.learning_goals
    )

    # Persentase progres visit aktif
    progress_pct = int((visit.visit_number / max(patient.total_visits, 1)) * 100)
    visit_pills_html = _build_visit_pills_html(patient)

    with st.container(border=True):
        # 1. Header Pasien + Badge Kesulitan & Waktu
        st.markdown(
            f"""
            <div style="display:flex; gap:12px; align-items:center; margin-bottom:10px;">
                {avatar_html}
                <div style="min-width:0; flex:1;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:3px;">
                        <span style="font-size:11.5px; font-weight:600; color:#455A64; background:#F1F5F9;
                                     padding:2px 8px; border-radius:999px;">
                            {visit.difficulty_icon} {visit.difficulty}
                        </span>
                        <span style="font-size:11.5px; color:#607D8B; font-weight:500;">
                            ⏱ {visit.estimated_time}m
                        </span>
                    </div>
                    <div style="font-size:18px; font-weight:700; color:#263238; line-height:1.2;
                                white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
                        {patient.name}
                    </div>
                    <div style="font-size:12.5px; color:#607D8B; margin-top:2px;">
                        {patient.age} Thn • {patient.gender}
                    </div>
                </div>
            </div>

            <!-- 2. Riwayat Medis Ringkas -->
            <div style="background:#F8FAFC; border-left:3px solid #E53935; padding:6px 10px;
                        border-radius:6px; margin-bottom:10px;">
                <div style="font-size:11px; font-weight:700; color:#607D8B; text-transform:uppercase; letter-spacing:0.4px;">
                    🩺 Riwayat Medis
                </div>
                <div style="font-size:12.5px; color:#263238; margin-top:2px; line-height:1.35;">
                    {history_text}
                </div>
            </div>

            <!-- 3. Progres Visit (Bar + Status V1/V2/V3) -->
            <div style="margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px; margin-bottom:4px;">
                    <span style="font-weight:700; color:#263238;">❤️ Visit {visit.visit_number}/{patient.total_visits}</span>
                    <span style="font-size:11.5px; color:#607D8B;">Selesai: {patient.completed_visits}/{patient.total_visits}</span>
                </div>
                <div style="width:100%; height:6px; background:#E5E7EB; border-radius:999px; overflow:hidden;">
                    <div style="width:{progress_pct}%; height:100%; background:#E53935; border-radius:999px;"></div>
                </div>
                {visit_pills_html}
            </div>

            <!-- 4. Learning Goals -->
            <div style="margin-bottom:10px;">
                <div style="font-size:11.5px; font-weight:700; color:#263238; margin-bottom:3px;">
                    🎯 Learning Goals
                </div>
                <ul style="margin:0; padding-left:16px;">
                    {goals_html}
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 5. Tombol Mulai Pemeriksaan (Tetap mempertahankan key & return bool asli)
        start = st.button(
            "❤️ Mulai Pemeriksaan",
            type="primary",
            use_container_width=True,
            key=f"start_{patient.id}",
        )

    return start