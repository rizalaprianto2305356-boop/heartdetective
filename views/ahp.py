"""
============================================================
Heart Detective
------------------------------------------------------------
File    : views/ahp.py
Version : 3.1.0

AHP Weighting Page

Responsibilities
----------------
- Menampilkan pairwise comparison D1-D6 (dua arah / resiprokal)
- Menghitung bobot AHP & consistency ratio (CR)
- Menyimpan hasil validasi ahli secara permanen ke JSON
- Memuat otomatis bobot tersimpan saat halaman dibuka
- Menerapkan bobot ke assessment aktif
============================================================
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import streamlit as st

from core.navigation import (
    go_to,
    PAGE_FEEDBACK,
)

from services.ahp_service import (
    DOMAINS,
    pair_list,
    build_matrix,
    calculate,
)

from services.scoring_service import (
    validate_weights,
    set_weights,
    calculate_assessment_score,
)


# ============================================================
# STORAGE PATH
# ============================================================

AHP_WEIGHTS_PATH = Path("data/config/ahp_weights.json")


# ============================================================
# DOMAIN INFORMATION
# ============================================================

DOMAIN_NAMES = {
    "D1": "Clinical Information",
    "D2": "Diagnostic Test Interpretation",
    "D3": "Diagnosis",
    "D4": "Diagnostic Reasoning",
    "D5": "Clinical Decision",
    "D6": "Decision Reasoning",
}

DOMAIN_DESCRIPTIONS = {
    "D1": "Kemampuan mengidentifikasi dan menggunakan informasi klinis yang relevan.",
    "D2": "Kemampuan menginterpretasikan hasil pemeriksaan diagnostik.",
    "D3": "Kemampuan menentukan diagnosis berdasarkan bukti klinis.",
    "D4": "Kemampuan menghubungkan bukti dan interpretasi menuju diagnosis.",
    "D5": "Kemampuan menentukan keputusan klinis yang sesuai dan aman.",
    "D6": "Kemampuan memberikan alasan terhadap keputusan klinis.",
}


# ============================================================
# SAATY SCALE (TWO-WAY / RECIPROCAL)
# ============================================================

def _build_saaty_options(left: str, right: str) -> dict[str, float]:
    """Build two-way Saaty scale options so experts can favor either left or right domain."""
    return {
        f"9 — {left} ekstrem lebih penting dari {right}": 9.0,
        f"8 — {left} sangat kuat–ekstrem lebih penting dari {right}": 8.0,
        f"7 — {left} sangat kuat lebih penting dari {right}": 7.0,
        f"6 — {left} kuat–sangat kuat lebih penting dari {right}": 6.0,
        f"5 — {left} kuat lebih penting dari {right}": 5.0,
        f"4 — {left} moderat–kuat lebih penting dari {right}": 4.0,
        f"3 — {left} moderat lebih penting dari {right}": 3.0,
        f"2 — {left} sama–moderat lebih penting dari {right}": 2.0,
        f"1 — {left} dan {right} sama penting": 1.0,
        f"1/2 — {right} sama–moderat lebih penting dari {left}": 1.0 / 2.0,
        f"1/3 — {right} moderat lebih penting dari {left}": 1.0 / 3.0,
        f"1/4 — {right} moderat–kuat lebih penting dari {left}": 1.0 / 4.0,
        f"1/5 — {right} kuat lebih penting dari {left}": 1.0 / 5.0,
        f"1/6 — {right} kuat–sangat kuat lebih penting dari {left}": 1.0 / 6.0,
        f"1/7 — {right} sangat kuat lebih penting dari {left}": 1.0 / 7.0,
        f"1/8 — {right} sangat kuat–ekstrem lebih penting dari {left}": 1.0 / 8.0,
        f"1/9 — {right} ekstrem lebih penting dari {left}": 1.0 / 9.0,
    }


# ============================================================
# PERSISTENCE HELPERS
# ============================================================

def _load_saved_ahp() -> dict[str, Any] | None:
    """Load saved AHP configuration from disk if it exists."""
    if not AHP_WEIGHTS_PATH.exists():
        return None
    try:
        return json.loads(AHP_WEIGHTS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def _save_ahp_to_disk(
    result: dict[str, Any],
    judgments: dict[tuple[str, str], float],
    expert_name: str,
) -> Path:
    """Persist validated AHP weights, CR, matrix, and judgments to JSON."""
    AHP_WEIGHTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    serialized_judgments = {
        f"{left}_{right}": float(val)
        for (left, right), val in judgments.items()
    }

    matrix = result.get("matrix")
    if hasattr(matrix, "tolist"):
        matrix = matrix.tolist()

    payload = {
        "expert_name": expert_name.strip(),
        "weights": {k: float(v) for k, v in result.get("weights", {}).items()},
        "lambda_max": float(result.get("lambda_max", 0.0)),
        "ci": float(result.get("ci", 0.0)),
        "ri": float(result.get("ri", 1.24)),
        "cr": float(result.get("cr", 0.0)),
        "judgments": serialized_judgments,
        "matrix": matrix,
        "saved_at": datetime.now(timezone.utc).isoformat(),
    }

    AHP_WEIGHTS_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return AHP_WEIGHTS_PATH


# ============================================================
# SESSION STATE
# ============================================================

JUDGMENTS_KEY = "ahp_judgments"
AHP_RESULT_KEY = "ahp_result"
AHP_APPLIED_KEY = "ahp_weights_applied"


def _initialize_state() -> None:
    """Initialize AHP session state and preload saved weights from disk if available."""
    saved = _load_saved_ahp()

    if JUDGMENTS_KEY not in st.session_state:
        restored_judgments: dict[tuple[str, str], float] = {}
        if saved and isinstance(saved.get("judgments"), dict):
            for pair_str, val in saved["judgments"].items():
                parts = pair_str.split("_")
                if len(parts) == 2:
                    restored_judgments[(parts[0], parts[1])] = float(val)
        st.session_state[JUDGMENTS_KEY] = restored_judgments

    if AHP_RESULT_KEY not in st.session_state:
        st.session_state[AHP_RESULT_KEY] = saved if saved else None

    if AHP_APPLIED_KEY not in st.session_state:
        st.session_state[AHP_APPLIED_KEY] = bool(saved)

    if saved and "ahp_weights" not in st.session_state:
        st.session_state["ahp_weights"] = saved.get("weights")


# ============================================================
# HELPERS
# ============================================================

def _pair_key(left: str, right: str) -> str:
    return f"ahp_pair_{left}_{right}"


def _get_pair_value(left: str, right: str) -> float:
    judgments = st.session_state.get(JUDGMENTS_KEY, {})
    return float(judgments.get((left, right), 1.0))


def _save_pair_value(left: str, right: str, value: float) -> None:
    if JUDGMENTS_KEY not in st.session_state:
        st.session_state[JUDGMENTS_KEY] = {}
    st.session_state[JUDGMENTS_KEY][(left, right)] = float(value)


def _format_pair_question(left: str, right: str) -> str:
    return (
        f"Dalam menilai clinical reasoning mahasiswa, "
        f"mana yang lebih penting: "
        f"**{left} — {DOMAIN_NAMES[left]}** "
        f"atau "
        f"**{right} — {DOMAIN_NAMES[right]}**?"
    )


def _get_selected_option(value: float, options: dict[str, float]) -> str:
    for label, numeric_value in options.items():
        if abs(numeric_value - value) < 1e-6:
            return label
    return next(iter(k for k, v in options.items() if abs(v - 1.0) < 1e-6))


def _build_judgments() -> dict[tuple[str, str], float]:
    judgments = {}
    for left, right in pair_list(DOMAINS):
        judgments[(left, right)] = float(_get_pair_value(left, right))
    return judgments


# ============================================================
# PAIRWISE COMPARISON
# ============================================================

def _render_pairwise_comparison() -> None:
    """Render 15 two-way pairwise comparisons for 6 domains."""
    st.subheader("⚖️ Pairwise Comparison")

    st.write(
        "Bandingkan tingkat kepentingan dua domain "
        "dalam menilai kemampuan clinical reasoning "
        "mahasiswa kedokteran."
    )

    st.info(
        "Gunakan skala Saaty 1–9. "
        "Nilai **1** berarti kedua domain sama penting. "
        "Pilih **2–9** jika domain kiri lebih penting, atau **1/2–1/9** jika domain kanan lebih penting."
    )

    pairs = pair_list(DOMAINS)

    for index, (left, right) in enumerate(pairs, start=1):
        st.markdown(f"### Perbandingan {index}")
        st.markdown(_format_pair_question(left, right))

        options = _build_saaty_options(left, right)
        option_labels = list(options.keys())

        current_value = _get_pair_value(left, right)
        current_label = _get_selected_option(current_value, options)

        selected_label = st.selectbox(
            "Tingkat kepentingan",
            option_labels,
            index=option_labels.index(current_label),
            key=_pair_key(left, right),
        )

        selected_value = options[selected_label]
        _save_pair_value(left, right, selected_value)

        st.caption(
            f"{left} : {DOMAIN_NAMES[left]} vs "
            f"{right} : {DOMAIN_NAMES[right]} → rasio = {selected_value:.4g}"
        )

        st.divider()


# ============================================================
# CALCULATE AHP
# ============================================================

def _calculate_ahp() -> None:
    """Build matrix and calculate AHP result."""
    try:
        judgments = _build_judgments()
        matrix = build_matrix(
            judgments=judgments,
            domains=DOMAINS,
        )
        result = calculate(
            matrix=matrix,
            domains=DOMAINS,
        )
        st.session_state[AHP_RESULT_KEY] = result
        st.session_state[AHP_APPLIED_KEY] = False
    except Exception as exc:
        st.error(f"Gagal menghitung AHP: {exc}")


# ============================================================
# RESULT DISPLAY
# ============================================================

def _display_ahp_result(result: dict) -> None:
    """Display AHP weights and consistency."""
    st.divider()
    st.subheader("📊 Hasil Bobot AHP")

    weights = result.get("weights", {})
    rows = []

    for domain in DOMAINS:
        weight = float(weights.get(domain, 0.0))
        rows.append(
            {
                "Domain": domain,
                "Clinical Reasoning": DOMAIN_NAMES[domain],
                "Bobot": round(weight, 6),
                "Persentase": f"{weight * 100:.2f}%",
            }
        )

    st.dataframe(rows, use_container_width=True, hide_index=True)

    st.subheader("🔎 Consistency Analysis")

    lambda_max = float(result.get("lambda_max", 0.0))
    ci = float(result.get("ci", 0.0))
    ri = float(result.get("ri", 1.24))
    cr = float(result.get("cr", 0.0))

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("λmax", f"{lambda_max:.6f}")
    with col2:
        st.metric("CI", f"{ci:.6f}")
    with col3:
        st.metric("RI", f"{ri:.2f}")
    with col4:
        st.metric("CR", f"{cr:.6f}")

    if cr <= 0.10:
        st.success(
            "Pairwise comparison memenuhi kriteria konsistensi AHP (CR ≤ 0,10)."
        )
    else:
        st.warning(
            "Pairwise comparison belum memenuhi kriteria konsistensi AHP (CR > 0,10). "
            "Silakan periksa kembali penilaian pairwise."
        )


# ============================================================
# SAVE & APPLY WEIGHTS
# ============================================================

def _save_and_apply_weights(result: dict, expert_name: str) -> None:
    """Save AHP weights permanently to disk and apply to active assessment if available."""
    weights = result.get("weights", {})

    if not validate_weights(weights):
        st.error(
            "Bobot AHP tidak valid. Pastikan bobot D1–D6 tersedia "
            "dan jumlahnya sama dengan 1."
        )
        return

    cr = float(result.get("cr", 0.0))
    if cr > 0.10:
        st.warning(
            "Bobot belum disimpan karena CR AHP lebih besar dari 0,10."
        )
        return

    try:
        judgments = _build_judgments()
        saved_path = _save_ahp_to_disk(
            result=result,
            judgments=judgments,
            expert_name=expert_name,
        )

        st.session_state["ahp_weights"] = weights
        st.session_state[AHP_APPLIED_KEY] = True

        # Jika ada assessment aktif di sesi ini, langsung hitung nilai akhirnya
        assessment = st.session_state.get("assessment_result")
        if assessment is not None:
            assessment = set_weights(
                assessment_result=assessment,
                weights=weights,
            )
            assessment = calculate_assessment_score(assessment)
            st.session_state["assessment_result"] = assessment

            final_score = assessment.get("final_score")
            if final_score is not None:
                st.subheader("🎯 Nilai Akhir")
                st.metric("Composite Score", f"{final_score:.2f} / 100")

        st.success(
            f"✅ Bobot AHP berhasil disimpan permanen ke `{saved_path}` "
            "dan akan otomatis digunakan untuk seluruh sesi penilaian."
        )

    except Exception as exc:
        st.error(f"Gagal menyimpan bobot AHP: {exc}")


# ============================================================
# MAIN VIEW
# ============================================================

def show() -> None:
    """Display AHP page."""
    _initialize_state()

    st.title("⚖️ AHP — Penentuan Bobot Clinical Reasoning")
    st.caption(
        "Analytical Hierarchy Process untuk menentukan "
        "bobot relatif domain D1–D6."
    )

    saved_data = _load_saved_ahp()
    if saved_data:
        validator = saved_data.get("expert_name") or "Validator Ahli"
        cr_saved = float(saved_data.get("cr", 0.0))
        st.success(
            f"📁 Bobot AHP tersimpan aktif (**Validator:** {validator} | "
            f"**CR:** {cr_saved:.4f}). Anda dapat langsung menggunakannya atau memperbarui penilaian di bawah."
        )
    else:
        st.info(
            "Bobot AHP berikut akan disimpan permanen setelah divalidasi untuk "
            "menghitung nilai akhir assessment D1–D6."
        )

    st.divider()

    with st.expander("ℹ️ Lihat Domain D1–D6", expanded=False):
        for domain in DOMAINS:
            st.markdown(f"**{domain} — {DOMAIN_NAMES[domain]}**")
            st.caption(DOMAIN_DESCRIPTIONS[domain])

    st.divider()

    _render_pairwise_comparison()

    st.divider()

    if st.button(
        "🧮 Hitung Bobot AHP",
        use_container_width=True,
        type="primary",
    ):
        _calculate_ahp()

    result = st.session_state.get(AHP_RESULT_KEY)

    if result is not None:
        _display_ahp_result(result)

        st.divider()
        st.subheader("💾 Simpan & Terapkan Bobot")

        default_expert = (saved_data or {}).get("expert_name", "")
        expert_name = st.text_input(
            "Nama / Gelar Validator (Dosen Kedokteran)",
            value=default_expert,
            placeholder="Contoh: dr. Budi Santoso, Sp.JP",
            key="ahp_expert_name",
        )

        if st.button(
            "💾 Simpan Permanen & Terapkan Bobot",
            use_container_width=True,
            type="primary",
        ):
            _save_and_apply_weights(result, expert_name)

    st.divider()

    if st.button(
        "⬅️ Kembali ke Feedback",
        use_container_width=True,
    ):
        go_to(PAGE_FEEDBACK)