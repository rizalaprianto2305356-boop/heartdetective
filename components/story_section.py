"""
============================================================
Heart Detective
------------------------------------------------------------
File    : story_section.py
Author  : Heart Detective Team
Version : 3.2.0

Description
-----------
Reusable UI components for the Story Screen:
- Visual Novel stage: Patient on left, Nurse & Doctor side-by-side on right
- Active speaker highlighted; inactive characters dimmed & stepped back
- Cumulative room-chat history log below the stage
============================================================
"""

from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path

import streamlit as st

from models.patient import Patient
from models.visit import Visit
from models.clinical_case import ClinicalCase


# ==========================================================
# Internal Helpers
# ==========================================================

def _get_image_base64(file_path: str | Path) -> str:
    """Konversi file gambar lokal ke base64 untuk injeksi HTML."""
    try:
        with open(file_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except (FileNotFoundError, TypeError):
        return ""


def _resolve_patient_avatar(patient: Patient | None) -> str:
    """Mencari path gambar pasien dari field avatar di JSON."""
    if patient is None:
        return "assets/patients/patient001.png"

    avatar_name = getattr(patient, "avatar", None) or f"{getattr(patient, 'id', 'patient001')}.png"
    candidates = [
        Path("assets/patients") / avatar_name,
        Path("assets/pasien") / avatar_name,
        Path("assets/patient") / avatar_name,
        Path("assets") / avatar_name,
    ]
    for path in candidates:
        if path.exists():
            return str(path)
    return str(candidates[0])


def _build_dialogue_sequence(
    case: ClinicalCase,
    patient: Patient | None = None,
) -> list[dict[str, str]]:
    """
    Mengubah dictionary `case.dialogue` menjadi list berurutan
    dengan metadata pembicara dan role ('patient', 'nurse', 'doctor').
    """
    dialogue = case.dialogue or {}
    patient_name = getattr(patient, "display_name", None) or getattr(patient, "name", "Pasien")

    sequence: list[dict[str, str]] = []

    nurse_intro = dialogue.get("nurse_intro", "")
    if nurse_intro:
        sequence.append({
            "speaker": "Suster Rina",
            "text": nurse_intro,
            "role": "nurse",
        })

    doctor_intro = dialogue.get("doctor_intro", "")
    if doctor_intro:
        sequence.append({
            "speaker": "Dokter",
            "text": doctor_intro,
            "role": "doctor",
        })

    patient_opening = dialogue.get("patient_opening", "")
    if patient_opening:
        sequence.append({
            "speaker": patient_name,
            "text": patient_opening,
            "role": "patient",
        })

    for response in dialogue.get("patient_responses", []):
        if isinstance(response, dict):
            text = response.get("text", response.get("response", str(response)))
        else:
            text = str(response)

        if text:
            sequence.append({
                "speaker": patient_name,
                "text": text,
                "role": "patient",
            })

    return sequence


def _dialogue_state_key(case: ClinicalCase) -> str:
    """Generate a stable session-state key for the current case."""
    dialogue = case.dialogue
    raw = json.dumps(
        dialogue,
        sort_keys=True,
        ensure_ascii=False,
        default=str,
    )
    digest = hashlib.md5(raw.encode("utf-8")).hexdigest()
    return f"story_dialogue_{digest}"


def _get_dialogue_step(case: ClinicalCase) -> int:
    """Return the current dialogue step."""
    key = _dialogue_state_key(case)
    if key not in st.session_state:
        st.session_state[key] = 0
    return st.session_state[key]


def _dialogue_is_complete(case: ClinicalCase) -> bool:
    """Return True when the entire dialogue has been displayed."""
    sequence = _build_dialogue_sequence(case)
    if not sequence:
        return True
    step = _get_dialogue_step(case)
    return step >= len(sequence) - 1


# ==========================================================
# Hero
# ==========================================================

def render_header(
    case: ClinicalCase,
) -> None:
    """Render hospital information."""
    story = case.story
    st.markdown("## 🏥 RS Harapan Sehat")

    department = story.get("department", "-")
    time = story.get("time", "-")
    st.caption(f"{department} • {time}")
    st.divider()


# ==========================================================
# Patient
# ==========================================================

def render_patient(
    patient: Patient,
    visit: Visit,
) -> None:
    """Render patient summary."""
    st.subheader(f"👤 {patient.display_name}")

    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Usia:** {patient.age}")
        st.write(f"**Jenis Kelamin:** {patient.gender}")
    with col2:
        st.write(f"**Pekerjaan:** {patient.occupation}")
        st.write(f"**Kesulitan:** {visit.difficulty_icon} {visit.difficulty}")

    st.info(visit.title)
    st.divider()


# ==========================================================
# Dialogue (3-Character Stage + Full Room Chat History)
# ==========================================================

def render_dialogue(
    case: ClinicalCase,
    patient: Patient | None = None,
) -> None:
    """
    Render character stage:
    - Left: Patient
    - Right: Nurse & Doctor standing side by side
    Followed by a cumulative room-chat log of all revealed messages.
    """
    st.markdown("### 💬 Percakapan")

    sequence = _build_dialogue_sequence(case, patient)
    if not sequence:
        st.info("Tidak ada percakapan pada kasus ini.")
        return

    state_key = _dialogue_state_key(case)
    total_steps = len(sequence)
    step = min(_get_dialogue_step(case), total_steps - 1)
    current = sequence[step]
    active_role = current["role"]  # 'patient', 'nurse', atau 'doctor'

    patient_img_b64 = _get_image_base64(_resolve_patient_avatar(patient))
    nurse_img_b64 = _get_image_base64("assets/nurse/suster_rina.png")
    doctor_img_b64 = _get_image_base64("assets/doktor/doctor.png")

    style_active = (
        "opacity: 1.0; transform: scale(1.06); filter: brightness(100%); "
        "transition: all 0.3s ease-in-out;"
    )
    style_inactive = (
        "opacity: 0.45; transform: scale(0.92); filter: brightness(45%); "
        "transition: all 0.3s ease-in-out;"
    )

    # --- 1. Panggung Karakter (Kiri: Pasien | Kanan: Suster & Dokter Sampingan) ---
    col_left, _, col_right = st.columns([1.0, 0.3, 1.3])

    # Sisi Kiri: Pasien
    with col_left:
        patient_style = style_active if active_role == "patient" else style_inactive
        if patient_img_b64:
            st.markdown(
                f'<div style="display: flex; justify-content: center; align-items: flex-end; height: 260px;">'
                f'<img src="data:image/png;base64,{patient_img_b64}" '
                f'style="max-height: 245px; width: auto; {patient_style}">'
                f'</div>',
                unsafe_allow_html=True,
            )

    # Sisi Kanan: Suster Rina & Dokter Berdampingan
    with col_right:
        nurse_style = style_active if active_role == "nurse" else style_inactive
        doctor_style = style_active if active_role == "doctor" else style_inactive

        nurse_html = (
            f'<img src="data:image/png;base64,{nurse_img_b64}" '
            f'style="max-height: 235px; width: auto; margin-right: -12px; {nurse_style}">'
            if nurse_img_b64 else ""
        )
        doctor_html = (
            f'<img src="data:image/png;base64,{doctor_img_b64}" '
            f'style="max-height: 245px; width: auto; {doctor_style}">'
            if doctor_img_b64 else ""
        )

        st.markdown(
            f'<div style="display: flex; justify-content: center; align-items: flex-end; gap: 8px; height: 260px;">'
            f'{nurse_html}{doctor_html}'
            f'</div>',
            unsafe_allow_html=True,
        )

    # --- 2. Room Chat (Menampilkan Semua Riwayat Percakapan Terbuka) ---
    visible_messages = sequence[: step + 1]
    chat_bubbles_html = ""

    for msg in visible_messages:
        role = msg["role"]
        is_patient_msg = role == "patient"

        align = "flex-start" if is_patient_msg else "flex-end"
        if role == "patient":
            bg_color = "#ffffff"
            border_color = "#e67e22"
            name_color = "#d35400"
        elif role == "nurse":
            bg_color = "#eefaf6"
            border_color = "#16a085"
            name_color = "#117864"
        else:  # doctor
            bg_color = "#e8f4fd"
            border_color = "#2980b9"
            name_color = "#1f618d"

        radius = "14px 14px 14px 2px" if is_patient_msg else "14px 14px 2px 14px"

        chat_bubbles_html += f"""
        <div style="display: flex; justify-content: {align}; margin-bottom: 10px;">
            <div style="
                max-width: 78%;
                background-color: {bg_color};
                border-radius: {radius};
                padding: 12px 16px;
                border-left: 4px solid {border_color};
                box-shadow: 0 2px 6px rgba(0,0,0,0.06);">
                <div style="font-size: 13px; font-weight: 700; color: {name_color}; margin-bottom: 4px;">
                    {msg['speaker']}
                </div>
                <div style="font-size: 15px; color: #2c3e50; line-height: 1.45;">
                    {msg['text']}
                </div>
            </div>
        </div>
        """

    st.markdown(
        f"""
        <div style="
            background-color: #f4f6f9;
            border-radius: 12px;
            padding: 16px 20px;
            margin-top: -10px;
            border: 1px solid #e1e8ed;
            max-height: 360px;
            overflow-y: auto;">
            {chat_bubbles_html}
        </div>
        <br>
        """,
        unsafe_allow_html=True,
    )

    # --- 3. Kontrol Navigasi Dialog ---
    col_reset, col_next = st.columns([1, 1], gap="medium")
    with col_reset:
        if step > 0:
            if st.button("🔄 Ulangi", key=f"dialogue_reset_{state_key}", use_container_width=True):
                st.session_state[state_key] = 0
                st.rerun()

    with col_next:
        if step < total_steps - 1:
            if st.button(
                f"💬 Lanjut Percakapan ({step + 1}/{total_steps})",
                key=f"dialogue_next_{state_key}",
                type="primary",
                use_container_width=True,
            ):
                st.session_state[state_key] += 1
                st.rerun()
        else:
            st.success(
                "✅ Percakapan awal selesai. "
                "Informasi pasien sudah dapat ditinjau."
            )

    st.divider()


# ==========================================================
# Clinical Summary
# ==========================================================

def render_summary(
    case: ClinicalCase,
) -> None:
    """Render clinical complaints only after the dialogue has been completed."""
    if not _dialogue_is_complete(case):
        st.info(
            "💡 Lanjutkan percakapan untuk "
            "mengumpulkan informasi pasien."
        )
        return

    st.markdown("### ❤️ Keluhan Utama")
    complaints = case.clinical.get("chief_complaint", [])

    if not complaints:
        st.caption("Belum ada keluhan utama yang tercatat.")
    else:
        for complaint in complaints:
            st.write(f"• {complaint}")

    st.divider()


# ==========================================================
# Action
# ==========================================================

def render_action(
    case: ClinicalCase,
) -> bool:
    """Render navigation button only after the dialogue has been completed."""
    if not _dialogue_is_complete(case):
        return False

    return st.button(
        "📋 Lanjut ke Medical Record",
        use_container_width=True,
    )