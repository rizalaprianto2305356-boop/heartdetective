"""
Heart Detective
Scoring Service

Responsibilities:
- Validate domain scores (0–4)
- Normalize domain scores
- Apply AHP weights
- Calculate final composite score

This service contains no UI code.
"""

from __future__ import annotations

from typing import Any


DOMAIN_KEYS = (
    "D1",
    "D2",
    "D3",
    "D4",
    "D5",
    "D6",
)

MIN_SCORE = 0
MAX_SCORE = 4
FINAL_SCORE_MAX = 100.0


# ============================================================
# RUBRIC
# ============================================================

RUBRIC = {
    "D1": {
        0: "Tidak ada informasi klinis yang dapat dinilai.",
        1: "Hanya mengidentifikasi sedikit temuan dan sebagian besar tidak relevan atau keliru.",
        2: "Mengidentifikasi beberapa informasi relevan, tetapi masih melewatkan cue penting atau mencampurkan informasi yang tidak relevan.",
        3: "Mengidentifikasi sebagian besar informasi klinis yang relevan dan menggunakannya dengan tepat.",
        4: "Mengidentifikasi informasi klinis utama secara lengkap, membedakan informasi penting dan tidak penting, serta mengintegrasikan temuan dengan baik.",
    },

    "D2": {
        0: "Tidak memberikan interpretasi pemeriksaan diagnostik.",
        1: "Interpretasi sebagian besar keliru atau tidak mampu mengidentifikasi temuan utama.",
        2: "Mengidentifikasi beberapa karakteristik dengan benar, tetapi masih terdapat kesalahan atau informasi penting yang terlewat.",
        3: "Sebagian besar karakteristik pemeriksaan diinterpretasikan dengan benar dan temuan utama dapat dijelaskan.",
        4: "Interpretasi akurat, lengkap, dan mampu mengintegrasikan temuan pemeriksaan untuk mendukung diagnosis.",
    },

    "D3": {
        0: "Tidak memberikan diagnosis.",
        1: "Diagnosis tidak sesuai dengan data klinis.",
        2: "Diagnosis sebagian masuk akal, tetapi terdapat ketidaksesuaian penting dengan temuan kasus.",
        3: "Diagnosis sesuai dengan sebagian besar bukti klinis.",
        4: "Diagnosis akurat, spesifik, dan konsisten dengan keseluruhan bukti klinis.",
    },

    "D4": {
        0: "Tidak memberikan penalaran diagnostik.",
        1: "Penalaran sangat terbatas, tidak relevan, atau bertentangan dengan data kasus.",
        2: "Menyebutkan bukti, tetapi hubungan antara bukti dan diagnosis masih lemah atau sebagian keliru.",
        3: "Menggunakan bukti yang relevan dan menunjukkan hubungan yang cukup logis menuju diagnosis.",
        4: "Mengintegrasikan bukti utama dan menjelaskan hubungan bukti → interpretasi → diagnosis secara koheren.",
    },

    "D5": {
        0: "Tidak memberikan keputusan klinis.",
        1: "Keputusan tidak sesuai atau berpotensi tidak aman.",
        2: "Keputusan sebagian sesuai, tetapi masih terdapat kekurangan penting.",
        3: "Keputusan sesuai dengan kondisi pasien dan cukup aman.",
        4: "Keputusan sangat sesuai, aman, dan menunjukkan prioritas klinis yang tepat.",
    },

    "D6": {
        0: "Tidak memberikan alasan keputusan.",
        1: "Alasan tidak relevan atau bertentangan dengan kondisi pasien.",
        2: "Memberikan sebagian alasan, tetapi hubungan antara kondisi dan keputusan masih lemah.",
        3: "Memberikan alasan yang relevan dan menunjukkan hubungan kondisi pasien dengan keputusan.",
        4: "Memberikan justifikasi berbasis bukti secara komprehensif, menghubungkan bukti → pertimbangan klinis → keputusan serta mempertimbangkan keselamatan pasien.",
    },
}


# ============================================================
# SCORE VALIDATION
# ============================================================

def validate_domain_score(score: int | None) -> bool:
    """
    Validate one domain score.

    Valid scores:
        0, 1, 2, 3, 4

    None is allowed when the domain has not been assessed yet.
    """

    if score is None:
        return True

    if not isinstance(score, int):
        return False

    return MIN_SCORE <= score <= MAX_SCORE


def set_domain_score(
    assessment_result: dict[str, Any],
    domain: str,
    score: int | None,
) -> dict[str, Any]:
    """
    Set the score of one clinical reasoning domain.
    """

    if domain not in DOMAIN_KEYS:
        raise ValueError(
            f"Unknown domain: {domain}. "
            f"Expected one of {DOMAIN_KEYS}."
        )

    if not validate_domain_score(score):
        raise ValueError(
            f"Invalid score for {domain}: {score}. "
            "Score must be an integer from 0 to 4 or None."
        )

    assessment_result["scores"][domain] = score

    return assessment_result


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_domain_score(score: int | None) -> float | None:
    """
    Convert a 0–4 domain score into a 0–1 normalized score.
    """

    if score is None:
        return None

    if not validate_domain_score(score):
        raise ValueError(
            f"Invalid domain score: {score}"
        )

    return score / MAX_SCORE


# ============================================================
# AHP WEIGHTS
# ============================================================

def validate_weights(
    weights: dict[str, float],
    tolerance: float = 1e-6,
) -> bool:
    """
    Validate AHP weights.

    Requirements:
    - All D1–D6 must exist.
    - Each weight must be non-negative.
    - Total weight must equal 1.
    """

    if set(weights.keys()) != set(DOMAIN_KEYS):
        return False

    for domain in DOMAIN_KEYS:
        weight = weights[domain]

        if not isinstance(weight, (int, float)):
            return False

        if weight < 0:
            return False

    total = sum(weights.values())

    return abs(total - 1.0) <= tolerance


def set_weights(
    assessment_result: dict[str, Any],
    weights: dict[str, float],
) -> dict[str, Any]:
    """
    Store validated AHP weights.
    """

    if not validate_weights(weights):
        raise ValueError(
            "Invalid AHP weights. "
            "Weights D1–D6 must be non-negative "
            "and their total must equal 1."
        )

    assessment_result["weights"] = dict(weights)

    return assessment_result


# ============================================================
# COMPOSITE SCORE
# ============================================================

def calculate_final_score(
    scores: dict[str, int | None],
    weights: dict[str, float],
) -> float | None:
    """
    Calculate the final composite score.

    Formula:

        Final Score =
            100 × Σ(weight_i × score_i / 4)

    All six domain scores must be available.
    """

    if set(scores.keys()) != set(DOMAIN_KEYS):
        raise ValueError(
            "Scores must contain D1–D6."
        )

    if not validate_weights(weights):
        raise ValueError(
            "Invalid AHP weights."
        )

    # Do not calculate a final score
    # if one or more domains have not been assessed.
    if any(scores[domain] is None for domain in DOMAIN_KEYS):
        return None

    weighted_sum = 0.0

    for domain in DOMAIN_KEYS:
        score = scores[domain]
        weight = weights[domain]

        normalized_score = normalize_domain_score(score)

        weighted_sum += weight * normalized_score

    return weighted_sum * FINAL_SCORE_MAX


def apply_final_score(
    assessment_result: dict[str, Any],
) -> dict[str, Any]:
    """
    Calculate and store the final composite score
    inside assessment_result.
    """

    scores = assessment_result.get("scores", {})
    weights = assessment_result.get("weights", {})

    # If AHP weights have not been supplied,
    # final score cannot be calculated yet.
    if not validate_weights(weights):
        assessment_result["final_score"] = None
        return assessment_result

    final_score = calculate_final_score(
        scores=scores,
        weights=weights,
    )

    assessment_result["final_score"] = final_score

    return assessment_result


# ============================================================
# DOMAIN SCORE SUMMARY
# ============================================================

def get_domain_score_summary(
    assessment_result: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """
    Return normalized score and rubric descriptor
    for each domain.
    """

    summary: dict[str, dict[str, Any]] = {}

    for domain in DOMAIN_KEYS:
        score = assessment_result["scores"].get(domain)

        summary[domain] = {
            "score": score,
            "max_score": MAX_SCORE,
            "normalized_score": normalize_domain_score(score),
            "rubric": (
                RUBRIC[domain].get(score)
                if score is not None
                else None
            ),
        }

    return summary


# ============================================================
# COMPLETE SCORE CALCULATION
# ============================================================

def calculate_assessment_score(
    assessment_result: dict[str, Any],
) -> dict[str, Any]:
    """
    Calculate all score-related information
    for the assessment result.

    Steps:
        1. Validate domain scores
        2. Normalize scores
        3. Apply AHP weights
        4. Calculate final score
    """

    scores = assessment_result.get("scores", {})
    weights = assessment_result.get("weights", {})

    # Validate all domain scores.
    for domain in DOMAIN_KEYS:
        score = scores.get(domain)

        if not validate_domain_score(score):
            raise ValueError(
                f"Invalid score for {domain}: {score}"
            )

    # Calculate final score.
    assessment_result = apply_final_score(
        assessment_result
    )

    # Add summary without changing the
    # original score structure.
    assessment_result["score_summary"] = (
        get_domain_score_summary(
            assessment_result
        )
    )

    return assessment_result