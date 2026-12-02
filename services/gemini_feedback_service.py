"""
============================================================
Heart Detective
------------------------------------------------------------
File    : gemini_feedback_service.py
Version : 1.2.0
============================================================
"""

from __future__ import annotations

import os
from typing import Any

import streamlit as st

try:
    from google import genai
    from google.genai import types
except ImportError:  # pragma: no cover
    genai = None  # type: ignore[assignment]
    types = None  # type: ignore[assignment]


FALLBACK_GEMINI_MODELS = (
    "gemini-3.1-pro-preview",
    "gemini-3-flash-preview",
    "gemini-3.1-pro-preview",
)


def _resolve_api_key() -> str | None:
    try:
        if "GEMINI_API_KEY" in st.secrets:
            val = str(st.secrets["GEMINI_API_KEY"]).strip()
            if val:
                return val
    except Exception:
        pass

    env_val = os.getenv("GEMINI_API_KEY", "").strip()
    return env_val or None


def _build_clinical_mentor_prompt(
    case: Any,
    assessment_result: dict[str, Any],
) -> str:
    assessment_cfg = getattr(case, "assessment", {}) or {}
    reference = assessment_cfg.get("reference", {}) or {}
    rubric = assessment_cfg.get("rubric", {}) or {}
    ecg_fields = rubric.get("ecg_interpretation", {}).get("fields", {})

    evidence = assessment_result.get("evidence", {}) or {}
    scores = assessment_result.get("scores", {}) or {}
    engine_notes = assessment_result.get("engine_notes", {}) or {}
    final_score = assessment_result.get("final_score")

    d1_ev = evidence.get("D1", {})
    d2_ev = evidence.get("D2", {})
    d3_ev = evidence.get("D3", {})
    d4_ev = evidence.get("D4", {})
    d5_ev = evidence.get("D5", {})
    d6_ev = evidence.get("D6", {})

    d1_selected = (
        (d1_ev.get("selected_information") or [])
        + (d1_ev.get("investigation") or [])
        + (d1_ev.get("relevant_cues") or [])
    )

    expected_ecg_str = ", ".join(
        f"{cfg.get('label', k)}: {cfg.get('expected')}"
        for k, cfg in ecg_fields.items()
        if isinstance(cfg, dict) and cfg.get("expected") is not None
    )

    return f"""Anda adalah Dosen Pembimbing Klinik Kardiologi pada simulasi edukasi kedokteran "Heart Detective".
Berikan umpan balik (feedback) pembelajaran yang konstruktif, ringkas, empatik, dan berbasis bukti klinis dalam Bahasa Indonesia kepada mahasiswa kedokteran berdasarkan hasil pengerjaan kasus berikut.

=== DATA KASUS & KUNCI REFERENSI ===
- ID Kasus: {getattr(case, 'id', '-')}
- Diagnosis Referensi (D3): {reference.get('diagnosis', '-')}
- Keputusan Klinis Referensi (D5): {reference.get('clinical_decision', '-')}
- Parameter EKG Referensi (D2): {expected_ecg_str or '-'}
- Bukti Kunci yang Diharapkan (D4): {', '.join(rubric.get('diagnostic_reasoning', {}).get('evidence_terms', []))}
- Bukti Kunci Keputusan (D6): {', '.join(rubric.get('decision_reasoning', {}).get('evidence_terms', []))}

=== JAWABAN & SKOR MAHASISWA ===
- Nilai Akhir Komposit (Berbobot AHP): {f"{final_score:.2f}/100" if isinstance(final_score, (int, float)) else "Belum dihitung"}
- D1 (Clinical Information) [Skor {scores.get('D1')}/4]:
  Pilihan mahasiswa: {', '.join(d1_selected) if d1_selected else '(Tidak memilih)'}
  Analisis sistem: {engine_notes.get('D1', '-')}
- D2 (ECG Interpretation) [Skor {scores.get('D2')}/4]:
  Irama={d2_ev.get('rhythm')}, Gelombang P={d2_ev.get('p_wave')}, QRS={d2_ev.get('qrs')}, Denyut Prematur={d2_ev.get('premature_beat')}, Kesimpulan={d2_ev.get('overall_interpretation')}, Catatan="{d2_ev.get('notes', '')}"
  Analisis sistem: {engine_notes.get('D2', '-')}
- D3 (Diagnosis) [Skor {scores.get('D3')}/4]:
  Jawaban mahasiswa: {d3_ev.get('diagnosis') or '(Kosong)'}
- D4 (Diagnostic Reasoning) [Skor {scores.get('D4')}/4]:
  Alasan mahasiswa: "{d4_ev.get('reasoning', '')}"
  Analisis sistem: {engine_notes.get('D4', '-')}
- D5 (Clinical Decision) [Skor {scores.get('D5')}/4]:
  Jawaban mahasiswa: {d5_ev.get('decision') or '(Kosong)'}
- D6 (Decision Reasoning) [Skor {scores.get('D6')}/4]:
  Alasan mahasiswa: "{d6_ev.get('reasoning', '')}"
  Analisis sistem: {engine_notes.get('D6', '-')}

=== INSTRUKSI PENULISAN UMPAN BALIK ===
Susun respons langsung dalam 4 bagian singkat menggunakan Markdown tanpa basa-basi pembuka:
1. **Apresiasi Kelebihan**: Soroti 1–2 aspek atau domain yang sudah dikerjakan dengan tepat oleh mahasiswa.
2. **Koreksi & Gap Penalaran Klinis**: Jelaskan secara spesifik bagian yang masih keliru atau terlewat (misalnya pengecoh D1 yang dipilih, parameter EKG D2 yang meleset, atau hubungan kausalitas di D4/D6 yang belum kuat). Jika semua skor sudah 4/4, berikan pengayaan klinis tingkat lanjut terkait kasus ini.
3. **Saran Perbaikan Penalaran (D2, D4, D6)**: Berikan contoh konkret bagaimana merangkai bukti anamnesis + vital signs + morfologi EKG menjadi kalimat penalaran klinis yang tajam.
4. **Fokus Belajar Berikutnya**: 1–2 poin singkat yang perlu diperdalam mahasiswa sebelum melanjutkan ke kunjungan/kasus berikutnya.
"""


def generate_gemini_feedback(
    case: Any,
    assessment_result: dict[str, Any],
    force_refresh: bool = False,
) -> dict[str, Any]:
    case_id = getattr(case, "id", "unknown")
    cache_key = f"gemini_feedback_{case_id}"

    evidence = assessment_result.get("evidence", {})
    scores = assessment_result.get("scores", {})
    signature = str((scores, evidence))
    sig_key = f"gemini_feedback_sig_{case_id}"

    if (
        not force_refresh
        and cache_key in st.session_state
        and st.session_state.get(sig_key) == signature
    ):
        return st.session_state[cache_key]

    if genai is None:
        return {
            "status": "unavailable",
            "content": "Library `google-genai` belum terpasang di virtual environment.",
        }

    api_key = _resolve_api_key()
    if not api_key:
        return {
            "status": "unavailable",
            "content": "API Key Gemini belum diatur di `.streamlit/secrets.toml`.",
        }

    prompt = _build_clinical_mentor_prompt(case, assessment_result)
    client = genai.Client(api_key=api_key)

    last_exc: Exception | None = None
    for model_name in FALLBACK_GEMINI_MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.4,
                    max_output_tokens=4096,
                    thinking_config=types.ThinkingConfig(thinking_budget=512),
                ),
            )
            text = (response.text or "").strip()
            if not text:
                raise RuntimeError("Respons kosong dari Gemini API.")

            result = {"status": "ok", "content": text}
            st.session_state[cache_key] = result
            st.session_state[sig_key] = signature
            return result
        except Exception as exc:
            last_exc = exc
            continue

    return {
        "status": "error",
        "content": f"Gagal memuat saran AI Mentor saat ini ({last_exc}). Anda tetap dapat meninjau hasil skor rubrik di atas.",
    }