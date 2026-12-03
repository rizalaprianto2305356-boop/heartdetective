"""
============================================================
Heart Detective
------------------------------------------------------------
File    : gsheet_sync_service.py
Description
-----------
Syncs completed session bundles from local SQLite to Google Sheets
so participant data is permanently preserved across Streamlit Cloud
restarts/sleeps.
============================================================
"""

from __future__ import annotations

import json
from typing import Any

import streamlit as st

try:
    import gspread
    from google.oauth2.service_account import Credentials
except ImportError:
    gspread = None  # type: ignore[assignment]
    Credentials = None  # type: ignore[assignment]

from services.session_recorder import get_recorder

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

SESSION_HEADERS = [
    "session_id",
    "player_id",
    "case_id",
    "status",
    "started_at",
    "finished_at",
    "final_score",
    "domain_scores_json",
    "indicator_scores_json",
]

RESPONSE_HEADERS = [
    "response_id",
    "session_id",
    "player_id",
    "case_id",
    "stage",
    "domain",
    "raw_text",
    "submitted_at",
]


def _get_spreadsheet():
    """Authenticate via Streamlit secrets and open target Google Spreadsheet."""
    if gspread is None or Credentials is None:
        return None

    gsheet_id = st.secrets.get("GSHEET_ID")
    sa_info = st.secrets.get("gcp_service_account")
    if not gsheet_id or not sa_info:
        return None

    creds = Credentials.from_service_account_info(dict(sa_info), scopes=SCOPES)
    client = gspread.authorize(creds)
    return client.open_by_key(gsheet_id)


def _get_or_create_worksheet(spreadsheet, title: str, headers: list[str]):
    """Retrieve worksheet by title or create it with header row."""
    try:
        ws = spreadsheet.worksheet(title)
    except Exception:
        ws = spreadsheet.add_worksheet(title=title, rows=1000, cols=len(headers) + 2)
        ws.append_row(headers, value_input_option="USER_ENTERED")
        return ws

    existing_first_row = ws.row_values(1)
    if not existing_first_row:
        ws.append_row(headers, value_input_option="USER_ENTERED")
    return ws


def sync_session_to_gsheet(session_id: str) -> tuple[bool, str]:
    """Push a completed session bundle to 'sessions' and 'responses' tabs in Google Sheets."""
    if not session_id:
        return False, "Session ID kosong."

    try:
        spreadsheet = _get_spreadsheet()
        if spreadsheet is None:
            return False, "Konfigurasi GSHEET_ID atau gcp_service_account belum diatur di Secrets."

        recorder = get_recorder()
        bundle: dict[str, Any] = recorder.build_session_bundle(session_id)
        identity = bundle.get("identity", {})
        assessment = bundle.get("assessment_results") or {}
        responses = bundle.get("player_responses", [])

        # 1. Simpan ringkasan sesi ke tab 'sessions'
        ws_sessions = _get_or_create_worksheet(spreadsheet, "sessions", SESSION_HEADERS)
        existing_session_ids = ws_sessions.col_values(1)
        if session_id not in existing_session_ids:
            session_row = [
                identity.get("session_id", ""),
                identity.get("player_id", ""),
                identity.get("case_id", ""),
                identity.get("status", ""),
                identity.get("started_at", ""),
                identity.get("finished_at", ""),
                assessment.get("final_score", ""),
                json.dumps(assessment.get("domain_scores", {}), ensure_ascii=False),
                json.dumps(assessment.get("indicator_scores", {}), ensure_ascii=False),
            ]
            ws_sessions.append_row(session_row, value_input_option="USER_ENTERED")

        # 2. Simpan detail jawaban teks pemain ke tab 'responses'
        if responses:
            ws_responses = _get_or_create_worksheet(spreadsheet, "responses", RESPONSE_HEADERS)
            existing_resp_ids = set(ws_responses.col_values(1))
            rows_to_add = []
            for resp in responses:
                rid = resp.get("response_id", "")
                if rid and rid not in existing_resp_ids:
                    rows_to_add.append([
                        rid,
                        identity.get("session_id", ""),
                        identity.get("player_id", ""),
                        identity.get("case_id", ""),
                        resp.get("stage", ""),
                        resp.get("domain", ""),
                        resp.get("raw_text", ""),
                        resp.get("submitted_at", ""),
                    ])
            if rows_to_add:
                ws_responses.append_rows(rows_to_add, value_input_option="USER_ENTERED")

        return True, "Data sesi berhasil disinkronkan ke Google Sheets."
    except Exception as exc:
        return False, f"Gagal sinkron ke Google Sheets: {exc}"