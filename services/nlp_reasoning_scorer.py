"""
============================================================
Heart Detective
------------------------------------------------------------
File    : nlp_reasoning_scorer.py
Version : 1.0.0

Hybrid Rule-Based + Supervised NLP Reasoning Scorer for
D4 (Diagnostic Reasoning) and D6 (Decision Reasoning).
============================================================
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import joblib
import numpy as np

MODEL_PATH = Path("assets/ml/reasoning_nlp_model.joblib")
_CACHED_BUNDLE: dict[str, Any] | None = None


def _get_nlp_model() -> Any | None:
    global _CACHED_BUNDLE
    if _CACHED_BUNDLE is None and MODEL_PATH.exists():
        try:
            _CACHED_BUNDLE = joblib.load(MODEL_PATH)
        except Exception:
            _CACHED_BUNDLE = {}
    if isinstance(_CACHED_BUNDLE, dict):
        return _CACHED_BUNDLE.get("pipeline")
    return None


def _compute_rule_score(
    text: str,
    evidence_terms: list[str],
    link_terms: list[str],
    selected_target: str | None = None,
) -> tuple[float, dict[str, Any]]:
    """
    Hitung skor berbasis aturan rubrik klinis (0.0 - 4.0) dan fitur penjelas.
    """
    clean = re.sub(r"\s+", " ", (text or "").strip())
    text_l = clean.lower()
    words = re.findall(r"[a-zA-Z0-9À-ÿ]+", text_l)
    word_count = len(words)

    if word_count == 0:
        return 0.0, {"word_count": 0, "evidence_hits": 0, "link_hits": 0, "target_aligned": False}

    # Deteksi teks terlalu pendek / asal ketik (tidak ada vokal atau < 3 kata)
    if word_count < 3 or not re.search(r"[aiueo]", text_l):
        return 0.0, {"word_count": word_count, "evidence_hits": 0, "link_hits": 0, "target_aligned": False}

    ev_hits = sum(1 for term in evidence_terms if term and term.lower() in text_l)
    lk_hits = sum(1 for term in link_terms if term and term.lower() in text_l)

    target_aligned = False
    if selected_target:
        # Ambil token bermakna dari diagnosis/keputusan yang dipilih pemain
        target_tokens = [
            tok for tok in re.findall(r"[a-z0-9]+", selected_target.lower())
            if len(tok) >= 3 and tok not in {"dan", "atau", "yang", "untuk", "dengan", "pada", "tanpa"}
        ]
        if target_tokens and any(tok in text_l for tok in target_tokens):
            target_aligned = True

    # Pemetaan skor rule-based (0 - 4) sesuai deskriptor rubrik
    if ev_hits == 0 and lk_hits == 0:
        rule_score = 1.0
    elif ev_hits >= 4 and lk_hits >= 2 and word_count >= 22:
        rule_score = 4.0
    elif ev_hits >= 2 and lk_hits >= 1 and word_count >= 12:
        rule_score = 3.0
    elif ev_hits >= 1:
        rule_score = 2.0
    else:
        rule_score = 1.0

    if target_aligned and rule_score < 4.0 and ev_hits >= 2:
        rule_score = min(4.0, rule_score + 0.5)

    meta = {
        "word_count": word_count,
        "evidence_hits": ev_hits,
        "link_hits": lk_hits,
        "target_aligned": target_aligned,
    }
    return rule_score, meta


def score_reasoning_hybrid(
    domain: str,
    text: str,
    rubric_criteria: dict[str, Any],
    selected_target: str | None = None,
) -> dict[str, Any]:
    """
    Gabungkan skor Rule-Based (bobot 55%) dan NLP Model (bobot 45%)
    menjadi skor bulat 0-4 beserta catatan diagnostik fitur NLP.
    """
    evidence_terms = [str(x) for x in rubric_criteria.get("evidence_terms", [])]
    link_terms = [str(x) for x in rubric_criteria.get("link_terms", [])]

    rule_score, meta = _compute_rule_score(
        text=text,
        evidence_terms=evidence_terms,
        link_terms=link_terms,
        selected_target=selected_target,
    )

    if rule_score == 0.0:
        return {
            "score": 0,
            "rule_score": 0.0,
            "nlp_score": 0.0,
            "meta": meta,
            "note": "Jawaban kosong atau tidak memuat penalaran klinis yang valid.",
        }

    pipeline = _get_nlp_model()
    if pipeline is not None:
        tagged = f"[{domain}] {text.strip()}"
        raw_nlp = float(pipeline.predict([tagged])[0])
        nlp_score = float(np.clip(raw_nlp, 0.0, 4.0))
        # Cegah model NLP memberi nilai tinggi pada teks yang tidak memuat bukti kasus sama sekali
        if meta["evidence_hits"] == 0:
            nlp_score = min(nlp_score, 1.5)
        combined = (0.55 * rule_score) + (0.45 * nlp_score)
    else:
        nlp_score = rule_score
        combined = rule_score

    final_int = int(np.clip(round(combined), 0, 4))

    note = (
        f"Hybrid Score {final_int}/4 (Rule: {rule_score:.1f}, NLP: {nlp_score:.1f} | "
        f"Bukti klinis: {meta['evidence_hits']}, Penghubung kausal: {meta['link_hits']}, "
        f"Jumlah kata: {meta['word_count']})."
    )

    return {
        "score": final_int,
        "rule_score": round(rule_score, 2),
        "nlp_score": round(nlp_score, 2),
        "meta": meta,
        "note": note,
    }