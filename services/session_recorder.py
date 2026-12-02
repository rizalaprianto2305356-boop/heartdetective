"""
============================================================
Heart Detective
------------------------------------------------------------
File    : session_recorder.py
Author  : Heart Detective Team
Version : 1.0.0

Description
-----------
Local SQLite + JSON session recorder for anonymous gameplay
tracking without user login.

Tracks:
- Player ID (anonymous player code)
- Session ID (unique attempt/session code)
- Case ID (clinical case identifier)
- Structured gameplay actions (game_logs)
- Raw textual responses (player_responses)
- Structured NLP outputs (nlp_results)
- Rule-Based indicator evaluations (rule_results)
- Final rubric & AHP scores (assessment_results)
============================================================
"""

from __future__ import annotations

import json
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import streamlit as st


DEFAULT_DB_PATH = Path("data/player_records/heart_detective.db")
DEFAULT_EXPORT_DIR = Path("data/player_records/sessions")


def _now_iso() -> str:
    """Return current ISO-8601 timestamp in UTC."""
    return datetime.now(timezone.utc).isoformat()


def _generate_code(prefix: str, length: int = 6) -> str:
    """Generate a short, readable uppercase alphanumeric code."""
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    token = "".join(secrets.choice(alphabet) for _ in range(length))
    return f"{prefix}-{token}"


class SessionRecorder:
    """SQLite-backed recorder for gameplay events, responses, and NLP/Rule outputs."""

    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_schema(self) -> None:
        """Create the 7 relational tables if they do not exist."""
        schema_sql = """
        CREATE TABLE IF NOT EXISTS players (
            player_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS game_sessions (
            session_id TEXT PRIMARY KEY,
            player_id TEXT NOT NULL,
            case_id TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'IN_PROGRESS',
            started_at TEXT NOT NULL,
            finished_at TEXT,
            FOREIGN KEY (player_id) REFERENCES players(player_id)
        );

        CREATE TABLE IF NOT EXISTS game_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            stage TEXT NOT NULL,
            domain TEXT NOT NULL,
            action_type TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES game_sessions(session_id)
        );

        CREATE TABLE IF NOT EXISTS player_responses (
            response_id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            stage TEXT NOT NULL,
            domain TEXT NOT NULL,
            raw_text TEXT NOT NULL,
            submitted_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES game_sessions(session_id)
        );

        CREATE TABLE IF NOT EXISTS nlp_results (
            nlp_id INTEGER PRIMARY KEY AUTOINCREMENT,
            response_id TEXT NOT NULL,
            concepts_json TEXT NOT NULL,
            evidence_json TEXT NOT NULL,
            relations_json TEXT NOT NULL,
            processed_at TEXT NOT NULL,
            FOREIGN KEY (response_id) REFERENCES player_responses(response_id)
        );

        CREATE TABLE IF NOT EXISTS rule_results (
            rule_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            indicator_id TEXT NOT NULL,
            rule_status TEXT NOT NULL,
            matched_rules_json TEXT NOT NULL,
            evaluated_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES game_sessions(session_id)
        );

        CREATE TABLE IF NOT EXISTS assessment_results (
            assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL UNIQUE,
            indicator_scores_json TEXT NOT NULL,
            domain_scores_json TEXT NOT NULL,
            final_score REAL,
            saved_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES game_sessions(session_id)
        );
        """
        with self._connect() as conn:
            conn.executescript(schema_sql)

    # ======================================================
    # Identity & Session Lifecycle
    # ======================================================

    def register_player(self, existing_player_id: str | None = None) -> str:
        """Create or retrieve an anonymous Player ID."""
        player_id = (existing_player_id or "").strip().upper() or _generate_code("P")
        with self._connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO players (player_id, created_at) VALUES (?, ?)",
                (player_id, _now_iso()),
            )
        return player_id

    def start_session(self, player_id: str, case_id: str) -> str:
        """Create a new Session ID bound to Player ID and Case ID."""
        self.register_player(player_id)
        session_id = _generate_code("S")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO game_sessions (session_id, player_id, case_id, status, started_at)
                VALUES (?, ?, ?, 'IN_PROGRESS', ?)
                """,
                (session_id, player_id, case_id, _now_iso()),
            )
        return session_id

    def update_session_status(self, session_id: str, status: str) -> None:
        """Update session status ('IN_PROGRESS', 'COMPLETED', 'ABANDONED', 'ERROR')."""
        finished_at = _now_iso() if status in {"COMPLETED", "ABANDONED", "ERROR"} else None
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE game_sessions
                SET status = ?, finished_at = COALESCE(?, finished_at)
                WHERE session_id = ?
                """,
                (status, finished_at, session_id),
            )

    # ======================================================
    # Gameplay Logs & Constructed Responses
    # ======================================================

    def log_gameplay_action(
        self,
        session_id: str,
        stage: str,
        domain: str,
        action_type: str,
        payload: dict[str, Any],
    ) -> None:
        """Record structured player actions (Medical Record cues, ECG selections, etc.)."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO game_logs (session_id, stage, domain, action_type, payload_json, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    stage,
                    domain,
                    action_type,
                    json.dumps(payload, ensure_ascii=False),
                    _now_iso(),
                ),
            )

    def save_player_response(
        self,
        session_id: str,
        stage: str,
        domain: str,
        raw_text: str,
    ) -> str:
        """Save raw textual response to be processed by the NLP pipeline."""
        response_id = _generate_code("RESP", length=8)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO player_responses (response_id, session_id, stage, domain, raw_text, submitted_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (response_id, session_id, stage, domain, raw_text.strip(), _now_iso()),
            )
        return response_id

    def save_nlp_result(
        self,
        response_id: str,
        concepts: list[str],
        evidence: list[dict[str, Any]],
        relations: list[dict[str, Any]],
    ) -> None:
        """Save structured NLP extraction output linked to response_id."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO nlp_results (response_id, concepts_json, evidence_json, relations_json, processed_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    response_id,
                    json.dumps(concepts, ensure_ascii=False),
                    json.dumps(evidence, ensure_ascii=False),
                    json.dumps(relations, ensure_ascii=False),
                    _now_iso(),
                ),
            )

    def save_rule_result(
        self,
        session_id: str,
        indicator_id: str,
        rule_status: str,
        matched_rules: list[str],
    ) -> None:
        """Save Rule-Based evaluation status for one of the 29 indicators."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO rule_results (session_id, indicator_id, rule_status, matched_rules_json, evaluated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    indicator_id,
                    rule_status,
                    json.dumps(matched_rules, ensure_ascii=False),
                    _now_iso(),
                ),
            )

    def save_assessment_result(
        self,
        session_id: str,
        indicator_scores: dict[str, int | None],
        domain_scores: dict[str, float | None],
        final_score: float | None,
    ) -> None:
        """Save final rubric (0-4) and AHP-weighted assessment result."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO assessment_results (
                    session_id, indicator_scores_json, domain_scores_json, final_score, saved_at
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    indicator_scores_json = excluded.indicator_scores_json,
                    domain_scores_json = excluded.domain_scores_json,
                    final_score = excluded.final_score,
                    saved_at = excluded.saved_at
                """,
                (
                    session_id,
                    json.dumps(indicator_scores, ensure_ascii=False),
                    json.dumps(domain_scores, ensure_ascii=False),
                    final_score,
                    _now_iso(),
                ),
            )

    # ======================================================
    # Export to Structured JSON
    # ======================================================

    def build_session_bundle(self, session_id: str) -> dict[str, Any]:
        """Assemble full session data (identity, logs, raw responses, NLP, rules, scores)."""
        with self._connect() as conn:
            session_row = conn.execute(
                "SELECT * FROM game_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if not session_row:
                raise ValueError(f"Session '{session_id}' tidak ditemukan.")

            logs = [
                {
                    "stage": r["stage"],
                    "domain": r["domain"],
                    "action_type": r["action_type"],
                    "payload": json.loads(r["payload_json"]),
                    "timestamp": r["timestamp"],
                }
                for r in conn.execute(
                    "SELECT * FROM game_logs WHERE session_id = ? ORDER BY log_id", (session_id,)
                ).fetchall()
            ]

            responses = []
            nlp_outputs = []
            for r in conn.execute(
                "SELECT * FROM player_responses WHERE session_id = ? ORDER BY submitted_at",
                (session_id,),
            ).fetchall():
                responses.append({
                    "response_id": r["response_id"],
                    "stage": r["stage"],
                    "domain": r["domain"],
                    "raw_text": r["raw_text"],
                    "submitted_at": r["submitted_at"],
                })
                for n in conn.execute(
                    "SELECT * FROM nlp_results WHERE response_id = ? ORDER BY nlp_id",
                    (r["response_id"],),
                ).fetchall():
                    nlp_outputs.append({
                        "response_id": r["response_id"],
                        "domain": r["domain"],
                        "concepts": json.loads(n["concepts_json"]),
                        "evidence": json.loads(n["evidence_json"]),
                        "relations": json.loads(n["relations_json"]),
                        "processed_at": n["processed_at"],
                    })

            rules = [
                {
                    "indicator_id": r["indicator_id"],
                    "rule_status": r["rule_status"],
                    "matched_rules": json.loads(r["matched_rules_json"]),
                    "evaluated_at": r["evaluated_at"],
                }
                for r in conn.execute(
                    "SELECT * FROM rule_results WHERE session_id = ? ORDER BY rule_id", (session_id,)
                ).fetchall()
            ]

            assess_row = conn.execute(
                "SELECT * FROM assessment_results WHERE session_id = ?", (session_id,)
            ).fetchone()
            assessment = None
            if assess_row:
                assessment = {
                    "indicator_scores": json.loads(assess_row["indicator_scores_json"]),
                    "domain_scores": json.loads(assess_row["domain_scores_json"]),
                    "final_score": assess_row["final_score"],
                    "saved_at": assess_row["saved_at"],
                }

        return {
            "identity": {
                "player_id": session_row["player_id"],
                "session_id": session_row["session_id"],
                "case_id": session_row["case_id"],
                "status": session_row["status"],
                "started_at": session_row["started_at"],
                "finished_at": session_row["finished_at"],
            },
            "game_logs": logs,
            "player_responses": responses,
            "nlp_results": nlp_outputs,
            "rule_results": rules,
            "assessment_results": assessment,
        }

    def export_session_json(
            self,
            session_id: str,
            output_dir: Path = DEFAULT_EXPORT_DIR,
        ) -> Path:
            """Write complete session bundle to data/player_records/players/<player_id>/<session_id>.json."""
            bundle = self.build_session_bundle(session_id)
            player_id = bundle["identity"]["player_id"]

            player_folder = Path(output_dir) / player_id
            player_folder.mkdir(parents=True, exist_ok=True)

            out_path = player_folder / f"{session_id}.json"
            out_path.write_text(
                json.dumps(bundle, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            return out_path

# ==========================================================
# Streamlit Session State Helpers
# ==========================================================

def get_recorder() -> SessionRecorder:
    """Return singleton SessionRecorder instance."""
    return SessionRecorder()


def ensure_player_id(existing_code: str | None = None) -> str:
    """Ensure active Player ID exists in st.session_state without requiring login."""
    recorder = get_recorder()
    if existing_code:
        pid = recorder.register_player(existing_code)
        st.session_state["player_id"] = pid
        return pid

    if not st.session_state.get("player_id"):
        st.session_state["player_id"] = recorder.register_player()

    return st.session_state["player_id"]


def begin_case_session(case_id: str) -> str:
    """Start and store a new Session ID when a player selects a patient/case."""
    recorder = get_recorder()
    player_id = ensure_player_id()
    session_id = recorder.start_session(player_id=player_id, case_id=case_id)
    st.session_state["session_id"] = session_id
    return session_id