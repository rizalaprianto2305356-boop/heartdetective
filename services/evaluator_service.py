"""
============================================================
Heart Detective
------------------------------------------------------------
File    : evaluator_service.py
Version : 1.1.0

Purpose
-------
Provide evaluation utilities for D1-D6, including
distractor-penalized scoring helpers for D1 and exact
alignment with updated D2, D3, and D5 case references.
============================================================
"""

from __future__ import annotations

from typing import Any

from services.scoring_service import (
    DOMAIN_KEYS,
    RUBRIC,
    validate_domain_score,
)


# ==========================================================
# DOMAIN INFORMATION
# ==========================================================

DOMAIN_DESCRIPTIONS = {
    "D1": "Clinical Information",
    "D2": "Diagnostic Test Interpretation",
    "D3": "Diagnosis",
    "D4": "Diagnostic Reasoning",
    "D5": "Clinical Decision",
    "D6": "Decision Reasoning",
}

DEFAULT_D1_DISTRACTORS = {
    "Riwayat imunisasi masa kecil",
    "Golongan darah dan rhesus",
    "Riwayat alergi kosmetik",
    "Foto Rontgen Pedis (Kaki)",
    "Tes Fungsi Hati (SGOT/SGPT)",
    "Audiometri Nada Murni",
    "USG Abdomen",
    "Tidak ada riwayat trauma kepala",
    "Bising usus normal pada auskultasi abdomen",
    "Refleks pupil isokor (+/+)",
    "Tidak ditemukan edema pada ekstremitas atas",
}


# ==========================================================
# EVALUATION RESULT
# ==========================================================

def create_empty_evaluation() -> dict[str, Any]:
    """Create an empty evaluation structure."""
    return {
        domain: {
            "score": None,
            "evidence": {},
            "evaluator_note": "",
        }
        for domain in DOMAIN_KEYS
    }


# ==========================================================
# EVIDENCE
# ==========================================================

def get_domain_evidence(
    assessment_result: dict[str, Any],
    domain: str,
) -> dict[str, Any]:
    """Retrieve evidence belonging to one domain."""
    if domain not in DOMAIN_KEYS:
        raise ValueError(f"Unknown domain: {domain}")
    evidence = assessment_result.get("evidence", {})
    return evidence.get(domain, {})


# ==========================================================
# RUBRIC
# ==========================================================

def get_domain_rubric(domain: str) -> dict[int, str]:
    """Return the 0-4 rubric for a domain."""
    if domain not in DOMAIN_KEYS:
        raise ValueError(f"Unknown domain: {domain}")
    return RUBRIC[domain]


def get_rubric_description(domain: str, score: int) -> str:
    """Return a specific rubric descriptor."""
    validate_domain_score(score)
    if domain not in DOMAIN_KEYS:
        raise ValueError(f"Unknown domain: {domain}")
    return RUBRIC[domain][score]


# ==========================================================
# OBJECTIVE SCORING WITH D1 DISTRACTOR PENALTY
# ==========================================================

def score_d1_with_distractor_penalty(
    d1_evidence: dict[str, Any],
    case_data: dict[str, Any],
) -> tuple[int, str]:
    """
    Score D1 (0-4) by rewarding relevant selections and penalizing
    any distractor options chosen by the learner.
    """
    rubric_cfg = (
        case_data.get("assessment", {})
        .get("rubric", {})
        .get("clinical_information", {})
    )

    expected_info = set(
        rubric_cfg.get(
            "expected_information",
            ["Keluhan utama", "Riwayat kejadian", "Kondisi umum", "Vital signs"],
        )
    )
    expected_inv = set(
        rubric_cfg.get(
            "expected_investigations",
            case_data.get("investigations", {}).get(
                "available", ["Medical History", "Vital Sign", "ECG"]
            ),
        )
    )
    expected_cues_raw = [
        item.lower() for item in rubric_cfg.get("relevant_findings", [])
    ]

    distractor_dict = rubric_cfg.get("distractors", {})
    all_distractors = set(DEFAULT_D1_DISTRACTORS)
    for vals in distractor_dict.values():
        if isinstance(vals, list):
            all_distractors.update(vals)

    chosen_info = set(d1_evidence.get("selected_information", []))
    chosen_inv = set(d1_evidence.get("investigation", []))
    chosen_cues = set(d1_evidence.get("relevant_cues", []))
    all_chosen = chosen_info | chosen_inv | chosen_cues

    if not all_chosen:
        return 0, "Tidak ada informasi klinis maupun pemeriksaan yang dipilih."

    # Hitung pilihan benar
    correct_info = len(chosen_info & expected_info)
    correct_inv = len(chosen_inv & expected_inv)
    correct_cues = 0
    for cue in chosen_cues:
        if cue in all_distractors:
            continue
        cue_norm = cue.lower().replace(":", "")
        if any(
            all(tok in cue_norm for tok in exp.replace(":", "").split()[:2])
            for exp in expected_cues_raw
        ):
            correct_cues += 1

    # Hitung penalti pengecoh yang ikut dicentang
    distractors_picked = len(all_chosen & all_distractors)

    total_expected = max(1, len(expected_info) + len(expected_inv) + max(1, len(expected_cues_raw)))
    raw_correct = correct_info + correct_inv + correct_cues
    net_correct = max(0, raw_correct - distractors_picked)
    ratio = net_correct / total_expected

    if ratio >= 0.80 and distractors_picked == 0:
        score = 4
    elif ratio >= 0.55 and distractors_picked <= 1:
        score = 3
    elif ratio >= 0.30:
        score = 2
    elif raw_correct > 0:
        score = 1
    else:
        score = 0

    note = (
        f"Benar: {raw_correct}/{total_expected} | "
        f"Pengecoh dipilih: {distractors_picked} (penalti -{distractors_picked})."
    )
    return score, note


def evaluate_objective_domains(
    assessment_result: dict[str, Any],
    case_data: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """
    Compute suggested rubric scores (0-4) for objective domains
    (D1, D2, D3, D5) using synced case references and D1 distractor penalties.
    D4 and D6 remain None for rubric/NLP evaluation.
    """
    evaluation = create_prototype_evaluation(assessment_result)
    assessment_cfg = case_data.get("assessment", {})
    reference = assessment_cfg.get("reference", {})
    ecg_fields = (
        assessment_cfg.get("rubric", {})
        .get("ecg_interpretation", {})
        .get("fields", {})
    )

    # D1 — Clinical Information (with distractor penalty)
    d1_ev = get_domain_evidence(assessment_result, "D1")
    d1_score, d1_note = score_d1_with_distractor_penalty(d1_ev, case_data)
    evaluation["D1"]["score"] = d1_score
    evaluation["D1"]["evaluator_note"] = d1_note

    # D2 — Diagnostic Test Interpretation
    d2_ev = get_domain_evidence(assessment_result, "D2")
    if d2_ev and ecg_fields:
        matched = 0
        checked = 0
        for field_key in ("rhythm", "p_wave", "qrs", "premature_beat", "overall_interpretation"):
            expected_val = ecg_fields.get(field_key, {}).get("expected")
            if expected_val:
                checked += 1
                if d2_ev.get(field_key) == expected_val:
                    matched += 1
        if checked > 0:
            ratio = matched / checked
            if ratio == 1.0:
                d2_score = 4
            elif ratio >= 0.75:
                d2_score = 3
            elif ratio >= 0.40:
                d2_score = 2
            elif matched > 0:
                d2_score = 1
            else:
                d2_score = 0
            evaluation["D2"]["score"] = d2_score
            evaluation["D2"]["evaluator_note"] = f"Kecocokan parameter ECG: {matched}/{checked}."

    # D3 — Diagnosis
    d3_ev = get_domain_evidence(assessment_result, "D3")
    expected_diag = reference.get("diagnosis")
    if d3_ev.get("diagnosis") and expected_diag:
        is_exact = d3_ev["diagnosis"] == expected_diag
        evaluation["D3"]["score"] = 4 if is_exact else 0
        evaluation["D3"]["evaluator_note"] = (
            "Diagnosis tepat sesuai referensi kasus."
            if is_exact
            else f"Diagnosis dipilih '{d3_ev['diagnosis']}', referensi '{expected_diag}'."
        )

    # D5 — Clinical Decision
    d5_ev = get_domain_evidence(assessment_result, "D5")
    expected_dec = reference.get("clinical_decision")
    if d5_ev.get("decision") and expected_dec:
        is_exact = d5_ev["decision"] == expected_dec
        evaluation["D5"]["score"] = 4 if is_exact else 1
        evaluation["D5"]["evaluator_note"] = (
            "Keputusan klinis sesuai referensi kasus."
            if is_exact
            else f"Keputusan dipilih '{d5_ev['decision']}', referensi '{expected_dec}'."
        )

    return evaluation


# ==========================================================
# SCORE & APPLY EVALUATION
# ==========================================================

def evaluate_domain(
    domain: str,
    score: int,
    evidence: dict[str, Any] | None = None,
    evaluator_note: str = "",
) -> dict[str, Any]:
    """Create an evaluation result for one domain."""
    if domain not in DOMAIN_KEYS:
        raise ValueError(f"Unknown domain: {domain}")
    validate_domain_score(score)
    return {
        "score": score,
        "evidence": evidence or {},
        "evaluator_note": evaluator_note.strip(),
        "rubric_description": RUBRIC[domain][score],
    }


def apply_domain_evaluation(
    assessment_result: dict[str, Any],
    domain: str,
    score: int,
    evaluator_note: str = "",
) -> dict[str, Any]:
    """Apply an evaluator-assigned score to assessment_result."""
    if domain not in DOMAIN_KEYS:
        raise ValueError(f"Unknown domain: {domain}")
    validate_domain_score(score)
    if "scores" not in assessment_result:
        assessment_result["scores"] = {}
    assessment_result["scores"][domain] = score
    return assessment_result


# ==========================================================
# EVALUATION SUMMARY & COMPLETENESS
# ==========================================================

def get_evaluation_summary(
    assessment_result: dict[str, Any],
) -> dict[str, Any]:
    """Return a compact D1-D6 evaluation summary."""
    summary = {}
    scores = assessment_result.get("scores", {})
    for domain in DOMAIN_KEYS:
        score = scores.get(domain)
        summary[domain] = {
            "name": DOMAIN_DESCRIPTIONS[domain],
            "score": score,
            "rubric": RUBRIC[domain].get(score) if score is not None else None,
            "evidence": get_domain_evidence(assessment_result, domain),
        }
    return summary


def is_evaluation_complete(assessment_result: dict[str, Any]) -> bool:
    """Check whether all D1-D6 have assigned scores."""
    scores = assessment_result.get("scores", {})
    return all(scores.get(domain) is not None for domain in DOMAIN_KEYS)


def get_missing_domains(assessment_result: dict[str, Any]) -> list[str]:
    """Return domains that have not been scored."""
    scores = assessment_result.get("scores", {})
    return [domain for domain in DOMAIN_KEYS if scores.get(domain) is None]


def create_prototype_evaluation(
    assessment_result: dict[str, Any],
) -> dict[str, Any]:
    """Create an evaluation container for prototype use."""
    evaluation = create_empty_evaluation()
    for domain in DOMAIN_KEYS:
        evaluation[domain]["evidence"] = get_domain_evidence(assessment_result, domain)
    return evaluation