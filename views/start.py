from __future__ import annotations

import base64
from pathlib import Path
import streamlit as st

from core.navigation import (
    go_to,
    PAGE_HOME,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@st.cache_data(show_spinner=False)
def _get_base64_image(image_path: Path) -> str | None:
    """Read local image and return base64 string if file exists."""
    if not image_path.exists():
        return None
    return base64.b64encode(image_path.read_bytes()).decode("utf-8")


def show() -> None:
    """Display the Start Screen with hospital yard background."""

    bg_path = PROJECT_ROOT / "assets" / "background" / "hospital_yard.png"
    bg_b64 = _get_base64_image(bg_path)

    if bg_b64:
        bg_css = f"""
        background-image:
            linear-gradient(180deg, rgba(248, 251, 255, 0.80) 0%, rgba(248, 251, 255, 0.90) 100%),
            url("data:image/png;base64,{bg_b64}") !important;
        background-size: cover !important;
        background-position: center !important;
        background-repeat: no-repeat !important;
        """
    else:
        bg_css = """
        background-color: #f8fbff !important;
        background-image:
            radial-gradient(circle at 15% 20%, rgba(25, 118, 210, 0.10) 0%, transparent 42%),
            radial-gradient(circle at 85% 80%, rgba(46, 125, 50, 0.08) 0%, transparent 42%) !important;
        """

    st.markdown(
        f"""<style>
[data-testid="stAppViewContainer"], .stApp {{
    {bg_css}
}}
[data-testid="stHeader"] {{
    background: transparent !important;
}}
</style>
<div style="text-align:center;max-width:720px;margin:2rem auto 1.6rem auto;padding:0 1rem;">
<div style="display:inline-block;background-color:rgba(255,255,255,0.85);border:1px solid rgba(25,118,210,0.2);color:#1565c0;font-size:0.78rem;font-weight:700;padding:0.4rem 1.1rem;border-radius:999px;letter-spacing:0.06em;margin-bottom:1.1rem;">SERIOUS GAME • CLINICAL REASONING</div>
<div style="display:flex;align-items:center;justify-content:center;gap:0.55rem;font-size:2.9rem;font-weight:800;color:#0f172a;margin-bottom:0.35rem;line-height:1.15;letter-spacing:-0.02em;">
<span style="font-size:2.5rem;line-height:1;">❤️</span>
<span>Heart Detective</span>
</div>
<div style="font-size:1.2rem;font-weight:600;color:#1976d2;margin-bottom:1.1rem;">Interactive Cardiology Case Simulation</div>
<p style="font-size:1rem;color:#334155;max-width:520px;margin:0 auto 1.6rem auto;line-height:1.65;text-wrap:balance;font-weight:500;">Latih kemampuan penalaran klinis Anda melalui simulasi kasus pasien, analisis rekam medis, interpretasi gelombang ECG, dan pengambilan keputusan berbasis bukti.</p>
<div style="height:3px;max-width:260px;margin:0 auto 1.6rem auto;background:linear-gradient(90deg,transparent,#e53935,#1976d2,transparent);border-radius:999px;"></div>
<div style="display:flex;justify-content:center;flex-wrap:wrap;gap:0.75rem;margin-bottom:1.4rem;">
<span style="background-color:rgba(255,255,255,0.92);border:1px solid #cbd5e1;color:#1e293b;font-size:0.86rem;font-weight:600;padding:0.5rem 1rem;border-radius:12px;box-shadow:0 2px 8px rgba(15,23,42,0.06);">📋 10 Kasus Pasien</span>
<span style="background-color:rgba(255,255,255,0.92);border:1px solid #cbd5e1;color:#1e293b;font-size:0.86rem;font-weight:600;padding:0.5rem 1rem;border-radius:12px;box-shadow:0 2px 8px rgba(15,23,42,0.06);">📈 Analisis Sinyal ECG</span>
<span style="background-color:rgba(255,255,255,0.92);border:1px solid #cbd5e1;color:#1e293b;font-size:0.86rem;font-weight:600;padding:0.5rem 1rem;border-radius:12px;box-shadow:0 2px 8px rgba(15,23,42,0.06);">🧠 Asesmen D1–D6</span>
</div>
<div style="font-size:0.95rem;font-style:italic;color:#475569;">“Think Like a Clinician, Not Like a Machine.”</div>
</div>""",
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1.3, 1.4, 1.3])

    with col2:
        if st.button(
            "❤️ Mulai Permainan",
            type="primary",
            use_container_width=True,
        ):
            go_to(PAGE_HOME)

    st.markdown(
        """<p style="text-align:center;color:#64748b;font-size:12px;margin-top:2rem;">Version 1.0.0 • Universitas Negeri Malang</p>""",
        unsafe_allow_html=True,
    )
    from services.admin_export_service import render_admin_data_panel
    render_admin_data_panel()

    st.divider()
st.subheader("☁️ Sinkronisasi Google Sheets")
if st.button("🔄 Sinkronkan Semua Sesi ke Google Sheets Sekarang", use_container_width=True):
    from services.gsheet_sync_service import sync_session_to_gsheet
    from services.session_recorder import get_recorder

    recorder = get_recorder()
    with recorder._connect() as conn:
        rows = conn.execute("SELECT session_id FROM game_sessions").fetchall()

    if not rows:
        st.warning("Belum ada sesi di database lokal untuk disinkronkan.")
    else:
        berhasil = 0
        pesan_terakhir = ""
        for r in rows:
            ok, msg = sync_session_to_gsheet(r["session_id"])
            pesan_terakhir = msg
            if ok:
                berhasil += 1
        if berhasil > 0:
            st.success(f"{berhasil} sesi berhasil dikirim ke Google Sheets!")
        else:
            st.error(pesan_terakhir)