"""
============================================================
Heart Detective
------------------------------------------------------------
File    : admin_export_service.py
Version : 1.1.0

Description
-----------
Provides password-protected admin utilities to inspect
respondent records in SQLite, export CSV / .db backups,
and trigger manual Google Sheets synchronization.
============================================================
"""

from __future__ import annotations

import csv
import io
import os
import sqlite3
from pathlib import Path

import streamlit as st

DB_PATH = Path("data/player_records/heart_detective.db")


def _get_admin_password() -> str:
    try:
        if "ADMIN_PASSWORD" in st.secrets:
            return str(st.secrets["ADMIN_PASSWORD"]).strip()
    except Exception:
        pass
    return os.getenv("ADMIN_PASSWORD", "admin123").strip()


def _table_to_csv_bytes(conn: sqlite3.Connection, table_name: str) -> bytes:
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM {table_name};")
    rows = cursor.fetchall()
    headers = [desc[0] for desc in cursor.description] if cursor.description else []

    buf = io.StringIO()
    writer = csv.writer(buf)
    if headers:
        writer.writerow(headers)
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8-sig")


def render_admin_data_panel() -> None:
    """Render collapsible admin panel to inspect, sync, & download respondent data."""
    with st.expander("🔐 Panel Peneliti / Admin (Rekap & Unduh Data Responden)"):
        pwd = st.text_input(
            "Masukkan Password Admin",
            type="password",
            key="admin_panel_password",
        )
        if not pwd:
            st.caption("Khusus peneliti untuk memantau jumlah responden dan mengunduh database.")
            return

        if pwd != _get_admin_password():
            st.error("Password admin salah.")
            return

        if not DB_PATH.exists():
            st.warning("File database belum terbentuk (belum ada responden yang memulai sesi).")
            return

        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

            def _count(tbl: str) -> int:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {tbl};")
                    return int(cursor.fetchone()[0])
                except sqlite3.OperationalError:
                    return 0

            c1, c2, c3 = st.columns(3)
            c1.metric("Total Responden", _count("players"))
            c2.metric("Total Sesi Kunjungan", _count("game_sessions"))
            c3.metric("Total Log Aktivitas", _count("game_logs"))

            st.divider()

            # Pratinjau data responden & sesi terbaru
            try:
                cursor.execute(
                    "SELECT * FROM game_sessions ORDER BY rowid DESC LIMIT 50;"
                )
                cols = [d[0] for d in cursor.description]
                data_rows = [dict(zip(cols, r)) for r in cursor.fetchall()]
                if data_rows:
                    st.markdown("**Pratinjau 50 Sesi Terbaru (`game_sessions`)**")
                    st.dataframe(data_rows, use_container_width=True)
            except sqlite3.OperationalError:
                pass

            st.divider()
            st.markdown("**Unduh Backup Data Penelitian**")

            col_db, col_csv1, col_csv2 = st.columns(3)
            with col_db:
                st.download_button(
                    label="⬇️ Unduh Database (.db)",
                    data=DB_PATH.read_bytes(),
                    file_name="heart_detective_responden.db",
                    mime="application/octet-stream",
                    use_container_width=True,
                )
            with col_csv1:
                st.download_button(
                    label="⬇️ Unduh Sesi (.csv)",
                    data=_table_to_csv_bytes(conn, "game_sessions"),
                    file_name="game_sessions.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            with col_csv2:
                st.download_button(
                    label="⬇️ Unduh Log Jawaban (.csv)",
                    data=_table_to_csv_bytes(conn, "game_logs"),
                    file_name="game_logs.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            st.divider()
            st.markdown("**☁️ Sinkronisasi Google Sheets**")
            if st.button(
                "🔄 Sinkronkan Semua Sesi ke Google Sheets Sekarang",
                use_container_width=True,
            ):
                from services.gsheet_sync_service import sync_session_to_gsheet

                try:
                    cursor.execute("SELECT session_id FROM game_sessions;")
                    session_rows = cursor.fetchall()
                except sqlite3.OperationalError:
                    session_rows = []

                if not session_rows:
                    st.warning("Belum ada sesi kunjungan di database lokal untuk disinkronkan.")
                else:
                    berhasil = 0
                    pesan_terakhir = ""
                    for (sid,) in session_rows:
                        ok, msg = sync_session_to_gsheet(sid)
                        pesan_terakhir = msg
                        if ok:
                            berhasil += 1
                    if berhasil > 0:
                        st.success(f"{berhasil} sesi berhasil dikirim ke Google Sheets!")
                    else:
                        st.error(pesan_terakhir)