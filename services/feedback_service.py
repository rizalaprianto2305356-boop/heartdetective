"""
============================================================
Heart Detective
------------------------------------------------------------
File    : feedback_service.py
Version : 1.1.0

Purpose
-------
Generate learner feedback from assessment results.

Responsibilities
----------------
- Read D1-D6 scores
- Read rubric descriptors
- Generate domain-level feedback
- Auto-attach persisted AHP weights when available
- Calculate final score when AHP weights are available
- Provide a compact feedback summary

This service contains no UI code.
============================================================
"""

from __future__ import annotations

from typing import Any

from services.assessment_service import load_persisted_ahp_weights
from services.scoring_service import (
    DOMAIN_KEYS,
    RUBRIC,
    MAX_SCORE,
    set_weights,
    calculate_assessment_score,
)


# ==========================================================
# DOMAIN NAMES
# ==========================================================

DOMAIN_NAMES = {
    "D1": "Clinical Information",
    "D2": "Diagnostic Test Interpretation",
    "D3": "Diagnosis",
    "D4": "Diagnostic Reasoning",
    "D5": "Clinical Decision",
    "D6": "Decision Reasoning",
}


# ==========================================================
# FEEDBACK TEMPLATES
# ==========================================================

FEEDBACK_BY_SCORE = {
    0: {
        "label": "Belum Terlihat",
        "message": (
            "Belum terdapat bukti yang cukup untuk menunjukkan "
            "kemampuan pada domain ini."
        ),
    },
    1: {
        "label": "Sangat Terbatas",
        "message": (
            "Kemampuan pada domain ini masih sangat terbatas. "
            "Perlu memperhatikan kembali informasi dan proses "
            "penalaran yang relevan dengan kasus."
        ),
    },
    2: {
        "label": "Sebagian",
        "message": (
            "Sebagian kemampuan sudah terlihat, tetapi masih "
            "terdapat kekurangan penting yang perlu diperbaiki."
        ),
    },
    3: {
        "label": "Baik",
        "message": (
            "Kemampuan pada domain ini sudah baik dan sebagian "
            "besar aspek yang dinilai telah terpenuhi."
        ),
    },
    4: {
        "label": "Sangat Baik",
        "message": (
            "Kemampuan pada domain ini sudah sangat baik, "
            "lengkap, dan menunjukkan integrasi penalaran "
            "yang kuat."
        ),
    },
}


# ==========================================================
# INTERNAL WEIGHT SYNC HELPER
# ==========================================================

def _ensure_weights_attached(
    assessment_result: dict[str, Any],
) -> dict[str, Any]:
    """
    Attach persisted AHP weights to assessment_result if weights
    are currently missing.
    """
    current_weights = assessment_result.get("weights", {})
    has_weights = any(v is not None for v in current_weights.values())

    if not has_weights:
        saved_weights = load_persisted_ahp_weights()
        if saved_weights is not None:
            assessment_result = set_weights(
                assessment_result=assessment_result,
                weights=saved_weights,
            )
            assessment_result["weights_applied"] = True

    return assessment_result


# ==========================================================
# SCORE VALIDATION
# ==========================================================

def _validate_score(score: int | None) -> None:
    """
    Validate domain score.
    """
    if score is None:
        return

    if not isinstance(score, int):
        raise ValueError(f"Invalid score type: {type(score).__name__}")

    if score < 0 or score > MAX_SCORE:
        raise ValueError(
            f"Invalid score: {score}. Score must be between 0 and 4."
        )


# ==========================================================
# DOMAIN FEEDBACK
# ==========================================================

def generate_domain_feedback(
    domain: str,
    score: int | None,
) -> dict[str, Any]:
    """
    Generate feedback for one clinical reasoning domain.
    """
    if domain not in DOMAIN_KEYS:
        raise ValueError(f"Unknown domain: {domain}")

    _validate_score(score)

    if score is None:
        return {
            "domain": domain,
            "domain_name": DOMAIN_NAMES[domain],
            "score": None,
            "max_score": MAX_SCORE,
            "label": "Belum Dinilai",
            "message": "Domain ini belum dinilai oleh evaluator.",
            "rubric": None,
        }

    feedback = FEEDBACK_BY_SCORE[score]

    return {
        "domain": domain,
        "domain_name": DOMAIN_NAMES[domain],
        "score": score,
        "max_score": MAX_SCORE,
        "label": feedback["label"],
        "message": feedback["message"],
        "rubric": RUBRIC[domain][score],
    }


# ==========================================================
# ALL DOMAIN FEEDBACK
# ==========================================================

def generate_all_feedback(
    assessment_result: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """
    Generate feedback for D1-D6.
    """
    scores = assessment_result.get("scores", {})

    return {
        domain: generate_domain_feedback(domain, scores.get(domain))
        for domain in DOMAIN_KEYS
    }


# ==========================================================
# ASSESSMENT COMPLETENESS
# ==========================================================

def is_assessment_scored(
    assessment_result: dict[str, Any],
) -> bool:
    """
    Return True when all D1-D6 have been scored.
    """
    scores = assessment_result.get("scores", {})
    return all(scores.get(domain) is not None for domain in DOMAIN_KEYS)


# ==========================================================
# MISSING SCORES
# ==========================================================

def get_missing_scores(
    assessment_result: dict[str, Any],
) -> list[str]:
    """
    Return domains that do not yet have scores.
    """
    scores = assessment_result.get("scores", {})
    return [domain for domain in DOMAIN_KEYS if scores.get(domain) is None]


# ==========================================================
# FINAL SCORE
# ==========================================================

def calculate_feedback_result(
    assessment_result: dict[str, Any],
) -> dict[str, Any]:
    """
    Calculate score-related information and generate feedback.

    Automatically attaches persisted AHP weights when available.
    """
    assessment_result = _ensure_weights_attached(assessment_result)
    assessment_result = calculate_assessment_score(assessment_result)
    assessment_result["feedback"] = generate_all_feedback(assessment_result)

    return assessment_result


# ==========================================================
# COMPLETE FEEDBACK SUMMARY
# ==========================================================

def build_feedback_summary(
    assessment_result: dict[str, Any],
) -> dict[str, Any]:
    """
    Build a compact summary for the feedback page.
    """
    assessment_result = _ensure_weights_attached(assessment_result)

    if is_assessment_scored(assessment_result) and assessment_result.get("final_score") is None:
        assessment_result = calculate_assessment_score(assessment_result)

    scores = assessment_result.get("scores", {})
    weights = assessment_result.get("weights", {})
    final_score = assessment_result.get("final_score")

    return {
        "case_id": assessment_result.get("case_id"),
        "domains": generate_all_feedback(assessment_result),
        "scores": {domain: scores.get(domain) for domain in DOMAIN_KEYS},
        "weights": {domain: weights.get(domain) for domain in DOMAIN_KEYS},
        "final_score": final_score,
        "is_scored": is_assessment_scored(assessment_result),
        "missing_scores": get_missing_scores(assessment_result),
    }