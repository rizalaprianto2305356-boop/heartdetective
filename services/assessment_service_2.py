"""
Heart Detective
Assessment Service

Responsibilities:
- Initialize assessment result
- Auto-load persisted AHP weights if validated
- Capture gameplay evidence
- Build assessment result from session state

This service contains no UI code.
"""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any


AHP_WEIGHTS_PATH = Path("data/config/ahp_weights.json")

DOMAIN_KEYS = (
    "D1",
    "D2",
    "D3",
    "D4",
    "D5",
    "D6",
)


def load_persisted_ahp_weights() -> dict[str, float] | None:
    """
    Load validated AHP weights from disk if available.
    """
    if not AHP_WEIGHTS_PATH.exists():
        return None
    try:
        data = json.loads(AHP_WEIGHTS_PATH.read_text(encoding="utf-8"))
        weights = data.get("weights")
        if isinstance(weights, dict) and all(domain in weights for domain in DOMAIN_KEYS):
            return {domain: float(weights[domain]) for domain in DOMAIN_KEYS}
    except Exception:
        return None
    return None


def create_empty_assessment(case_id: str) -> dict[str, Any]:
    """
    Create a new empty assessment structure, pre-populated with
    persisted AHP weights when available.
    """
    saved_weights = load_persisted_ahp_weights()

    weights = (
        saved_weights
        if saved_weights is not None
        else {
            "D1": None,
            "D2": None,
            "D3": None,
            "D4": None,
            "D5": None,
            "D6": None,
        }
    )

    return {
        "case_id": case_id,
        "evidence": {
            "D1": {},
            "D2": {},
            "D3": {},
            "D4": {},
            "D5": {},
            "D6": {},
        },
        "scores": {
            "D1": None,
            "D2": None,
            "D3": None,
            "D4": None,
            "D5": None,
            "D6": None,
        },
        "weights": weights,
        "weights_applied": saved_weights is not None,
        "final_score": None,
    }


def initialize_assessment(
    case_id: str,
) -> dict[str, Any]:
    """
    Initialize assessment for the current case.

    If an assessment already exists for the same case,
    keep the existing assessment and attach persisted AHP weights
    if not yet applied.
    """
    import streamlit as st

    existing = st.session_state.get("assessment_result")

    if existing is None or existing.get("case_id") != case_id:
        existing = create_empty_assessment(case_id)
        save_assessment_to_session(st.session_state, existing)
    else:
        current_weights = existing.get("weights", {})
        if not any(v is not None for v in current_weights.values()):
            saved_weights = load_persisted_ahp_weights()
            if saved_weights is not None:
                existing["weights"] = saved_weights
                existing["weights_applied"] = True
                save_assessment_to_session(st.session_state, existing)

    return existing


def set_domain_evidence(
    domain: str,
    evidence: dict[str, Any],
) -> dict[str, Any]:
    """
    Save evidence for one clinical reasoning domain.
    """
    import streamlit as st

    if domain not in DOMAIN_KEYS:
        raise ValueError(f"Unknown domain: {domain}")

    assessment = st.session_state.get("assessment_result")

    if assessment is None:
        raise RuntimeError("Assessment has not been initialized.")

    assessment["evidence"][domain] = deepcopy(evidence)

    save_assessment_to_session(st.session_state, assessment)

    return assessment


def build_assessment_from_session(
    session_state: Any,
    case_id: str,
) -> dict[str, Any]:
    """
    Build assessment result from Streamlit session state.

    Raw learner answers are stored as evidence.
    """
    result = create_empty_assessment(case_id)

    # ----------------------------------------------------------
    # D1 — Clinical Information
    # ----------------------------------------------------------
    result["evidence"]["D1"] = {
        "selected_information": session_state.get(
            f"medical_record_selected_{case_id}",
            session_state.get("medical_record_selected", []),
        ),
        "investigation": session_state.get(
            f"medical_record_investigation_{case_id}",
            session_state.get("medical_record_investigation", []),
        ),
        "relevant_cues": session_state.get(
            f"medical_record_relevant_cues_{case_id}",
            session_state.get("medical_record_relevant_cues", []),
        ),
    }

    # ----------------------------------------------------------
    # D2 — Diagnostic Test Interpretation
    # ----------------------------------------------------------
    result["evidence"]["D2"] = {
        "rhythm": session_state.get(f"ecg_rhythm_{case_id}"),
        "p_wave": session_state.get(f"ecg_p_wave_{case_id}"),
        "qrs": session_state.get(f"ecg_qrs_{case_id}"),
        "premature_beat": session_state.get(f"ecg_premature_beat_{case_id}"),
        "overall_interpretation": session_state.get(f"ecg_interpretation_{case_id}"),
        "notes": session_state.get(f"ecg_notes_{case_id}", ""),
    }

    # ----------------------------------------------------------
    # D3 — Diagnosis
    # ----------------------------------------------------------
    result["evidence"]["D3"] = {
        "diagnosis": session_state.get("diagnosis_answer"),
    }

    # ----------------------------------------------------------
    # D4 — Diagnostic Reasoning
    # ----------------------------------------------------------
    result["evidence"]["D4"] = {
        "reasoning": session_state.get("diagnosis_reasoning", ""),
        "evidence_used": session_state.get("diagnostic_evidence_used", []),
    }

    # ----------------------------------------------------------
    # D5 — Clinical Decision
    # ----------------------------------------------------------
    result["evidence"]["D5"] = {
        "decision": session_state.get("clinical_decision"),
    }

    # ----------------------------------------------------------
    # D6 — Decision Reasoning
    # ----------------------------------------------------------
    result["evidence"]["D6"] = {
        "reasoning": session_state.get("decision_reasoning", ""),
    }

    return result


def save_assessment_to_session(
    session_state: Any,
    assessment_result: dict[str, Any],
) -> None:
    """
    Store the complete assessment result in Streamlit session state.
    """
    session_state["assessment_result"] = deepcopy(assessment_result)


def get_assessment_from_session(
    session_state: Any,
) -> dict[str, Any] | None:
    """
    Retrieve assessment result from session.
    """
    return session_state.get("assessment_result")