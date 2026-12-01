"""Assessment engine for Heart Detective.

Integrates distractor-penalized D1 scoring (matching UI dropdown categories and
detailed findings), hybrid structured + NLP D2 scoring, flexible D3/D5 reference
matching, and Hybrid Rule-Based + Supervised NLP scoring for D4 and D6.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from services.nlp_reasoning_scorer import score_reasoning_hybrid
from services.rubric import DRAFT_RUBRIC_VERSION, RUBRIC_DESCRIPTORS

DOMAINS = ("D1", "D2", "D3", "D4", "D5", "D6")
DOMAIN_NAMES = {
    "D1": "Clinical Information",
    "D2": "ECG Interpretation",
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

VALID_D1_CATEGORIES = {
    "Keluhan utama",
    "Riwayat kejadian",
    "Kondisi umum",
    "Vital signs",
    "Pemeriksaan fisik",
    "Riwayat penyakit dahulu",
    "Faktor risiko",
}


@dataclass(frozen=True, slots=True)
class DomainScore:
    domain: str
    name: str
    score: float | None
    status: str
    note: str = ""


class AssessmentEngine:
    """Evaluate structured learner evidence using the case assessment contract."""

    def evaluate(self, case: Any, answers: dict[str, Any]) -> dict[str, Any]:
        assessment = case.assessment or {}
        reference = assessment.get("reference", {}) or {}
        rubric = assessment.get("rubric", {}) or {}

        selected_diag = answers.get("diagnosis")
        selected_dec = answers.get("clinical_decision")

        scores = [
            self._score_d1(rubric, answers.get("clinical_information", [])),
            self._score_d2(reference, rubric, answers.get("ecg_interpretation", {})),
            self._score_diagnosis(reference, selected_diag),
            self._score_reasoning(rubric, answers.get("diagnosis_reasoning", ""), selected_diag),
            self._score_decision(reference, selected_dec),
            self._score_decision_reasoning(reference, rubric, answers.get("decision_reasoning", ""), selected_dec),
        ]

        scored = [item for item in scores if item.score is not None]
        weights = self._validated_weights(assessment.get("weights"))
        weighted_percentage = None
        if weights and scored:
            active_weight_sum = sum(weights[item.domain] for item in scored)
            if active_weight_sum > 0:
                weighted_percentage = sum(
                    (item.score / 4.0) * 100.0 * (weights[item.domain] / active_weight_sum)
                    for item in scored
                )

        draft_percentage = (
            sum(item.score for item in scored) / (4 * len(scored)) * 100
            if scored else None
        )
        final_percentage = weighted_percentage if weighted_percentage is not None else draft_percentage

        return {
            "domains": [
                {
                    "domain": item.domain,
                    "name": item.name,
                    "score": item.score,
                    "status": item.status,
                    "note": item.note,
                }
                for item in scores
            ],
            "scored_domain_count": len(scored),
            "draft_percentage": round(draft_percentage, 1) if draft_percentage is not None else None,
            "weighted_percentage": round(weighted_percentage, 1) if weighted_percentage is not None else None,
            "final_percentage": round(final_percentage, 1) if final_percentage is not None else None,
            "weights_applied": weighted_percentage is not None,
            "weights": weights,
            "pass_fail_applied": False,
            "rubric_version": assessment.get("rubric_version", DRAFT_RUBRIC_VERSION),
            "rubric_descriptors": RUBRIC_DESCRIPTORS,
        }

    @staticmethod
    def _validated_weights(raw_weights: Any) -> dict[str, float] | None:
        if not isinstance(raw_weights, dict):
            return None
        try:
            weights = {domain: float(raw_weights[domain]) for domain in DOMAINS}
        except (KeyError, TypeError, ValueError):
            return None
        if any(value <= 0 for value in weights.values()):
            return None
        total = sum(weights.values())
        if total <= 0:
            return None
        return {domain: value / total for domain, value in weights.items()}

    @staticmethod
    def _score_d1(rubric: dict[str, Any], selected: list[str]) -> DomainScore:
        criteria = rubric.get("clinical_information", {}) or {}
        expected_detail = set(criteria.get("relevant_findings", []))
        if not expected_detail:
            return DomainScore("D1", DOMAIN_NAMES["D1"], None, "not_configured", "Clinical information criteria are not configured.")

        expected_all = expected_detail | VALID_D1_CATEGORIES

        distractor_dict = criteria.get("distractors", {}) or {}
        distractors = set(DEFAULT_D1_DISTRACTORS)
        for vals in distractor_dict.values():
            if isinstance(vals, list):
                distractors.update(vals)

        selected_set = set(selected or [])
        relevant_hits = len(expected_all & selected_set)
        penalties = len(distractors & selected_set)

        target_denom = min(max(len(expected_detail), 4), 5)
        net_hits = max(0, relevant_hits - penalties)
        score = min(4.0, round((net_hits / target_denom) * 4, 1))
        note = f"Temuan/kategori relevan: {relevant_hits} | Pengecoh dipilih: {penalties} (penalti -{penalties})."
        return DomainScore("D1", DOMAIN_NAMES["D1"], score, "scored", note)

    @staticmethod
    def _score_d2(reference: dict[str, Any], rubric: dict[str, Any], answer: dict[str, Any]) -> DomainScore:
        criteria = rubric.get("ecg_interpretation", {}) or {}
        fields = criteria.get("fields", {}) or {}
        if not fields:
            return DomainScore("D2", DOMAIN_NAMES["D2"], None, "not_configured", "ECG interpretation criteria are not configured.")
        if not answer:
            return DomainScore("D2", DOMAIN_NAMES["D2"], 0, "scored", "No ECG interpretation submitted.")

        hits = 0
        total = 0
        expected_terms: list[str] = []
        for field, config in fields.items():
            expected = config.get("expected")
            if expected is None:
                continue
            total += 1
            expected_terms.append(str(expected))
            actual = answer.get(field)
            if isinstance(expected, list):
                if actual in expected:
                    hits += 1
            elif str(actual).strip().lower() == str(expected).strip().lower():
                hits += 1

        structured_score = (hits / total) * 4.0 if total else 0.0
        notes_text = str(answer.get("notes", "")).strip()

        if notes_text:
            d2_criteria = {
                "evidence_terms": expected_terms + ["irama", "gelombang p", "qrs", "r-r", "kotak", "prematur", "sinus"],
                "link_terms": ["dengan", "disertai", "sehingga", "menunjukkan", "tampak", "mengarah"],
            }
            nlp_res = score_reasoning_hybrid(
                "D2",
                notes_text,
                d2_criteria,
                selected_target=answer.get("overall_interpretation"),
            )
            notes_score = float(nlp_res["score"])
            final_score = round((0.70 * structured_score) + (0.30 * notes_score), 1)
            note = (
                f"Parameter ECG: {hits}/{total} (skor {structured_score:.1f}/4) | "
                f"Catatan Interpretasi NLP: {notes_score:.0f}/4."
            )
        else:
            final_score = round(0.70 * structured_score, 1)
            note = f"Parameter ECG: {hits}/{total} | Catatan interpretasi tidak diisi."

        return DomainScore("D2", DOMAIN_NAMES["D2"], final_score, "scored", note)

    @staticmethod
    def _score_diagnosis(reference: dict[str, Any], answer: str | None) -> DomainScore:
        expected = reference.get("diagnosis")
        if not expected:
            return DomainScore("D3", DOMAIN_NAMES["D3"], None, "not_configured", "Diagnosis reference is not configured.")
        if not answer:
            return DomainScore("D3", DOMAIN_NAMES["D3"], 0, "scored", "No diagnosis submitted.")
        normalized = answer.lower().strip()
        expected_normalized = str(expected).lower().strip()
        aliases = [expected_normalized]
        if "pvc" in expected_normalized:
            aliases.extend(["pvc", "premature ventricular contraction", "ves"])
        correct = any(alias in normalized for alias in aliases)
        return DomainScore("D3", DOMAIN_NAMES["D3"], 4 if correct else 0, "scored", "Diagnosis dievaluasi terhadap referensi tervalidasi.")

    @staticmethod
    def _score_reasoning(rubric: dict[str, Any], text: str, selected_diag: str | None = None) -> DomainScore:
        criteria = rubric.get("diagnostic_reasoning", {}) or {}
        if not criteria.get("evidence_terms") and not criteria.get("link_terms"):
            return DomainScore("D4", DOMAIN_NAMES["D4"], None, "not_configured", "Diagnostic reasoning criteria are not configured.")
        res = score_reasoning_hybrid("D4", text, criteria, selected_target=selected_diag)
        return DomainScore("D4", DOMAIN_NAMES["D4"], res["score"], "scored", res["note"])

    @staticmethod
    def _score_decision(reference: dict[str, Any], answer: str | None) -> DomainScore:
        expected = reference.get("clinical_decision")
        if not expected:
            return DomainScore("D5", DOMAIN_NAMES["D5"], None, "not_configured", "Clinical decision reference is not configured.")
        if not answer:
            return DomainScore("D5", DOMAIN_NAMES["D5"], 0, "scored", "No clinical decision submitted.")
        ans_l = str(answer).strip().lower()
        exp_l = str(expected).strip().lower()
        exact_or_sub = (ans_l == exp_l) or (exp_l in ans_l) or (ans_l in exp_l)
        if not exact_or_sub:
            exp_tokens = {
                w for w in exp_l.split()
                if len(w) >= 4 and w not in {"untuk", "dengan", "yang", "dan", "pada"}
            }
            ans_tokens = {w for w in ans_l.split() if len(w) >= 4}
            overlap = len(exp_tokens & ans_tokens) / max(len(exp_tokens), 1)
            exact_or_sub = overlap >= 0.6
        return DomainScore(
            "D5",
            DOMAIN_NAMES["D5"],
            4 if exact_or_sub else 0,
            "scored",
            "Keputusan klinis dievaluasi terhadap referensi tervalidasi.",
        )

    @staticmethod
    def _score_decision_reasoning(
        reference: dict[str, Any],
        rubric: dict[str, Any],
        text: str,
        selected_dec: str | None = None,
    ) -> DomainScore:
        criteria = rubric.get("decision_reasoning", {}) or {}
        if not criteria.get("evidence_terms") and not criteria.get("link_terms"):
            return DomainScore("D6", DOMAIN_NAMES["D6"], None, "not_configured", "Decision reasoning criteria are not configured.")
        res = score_reasoning_hybrid("D6", text, criteria, selected_target=selected_dec)
        return DomainScore("D6", DOMAIN_NAMES["D6"], res["score"], "scored", res["note"])