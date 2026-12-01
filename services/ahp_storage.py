from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import streamlit as st

AHP_WEIGHTS_PATH = Path("data/config/ahp_weights.json")


def save_ahp_weights(
    weights: dict[str, float],
    consistency_ratio: float | None = None,
    expert_name: str = "",
    pairwise_matrix: list[list[float]] | None = None,
) -> Path:
    """Save validated AHP weights permanently to JSON and update session_state."""
    AHP_WEIGHTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    payload: dict[str, Any] = {
        "weights": weights,
        "consistency_ratio": consistency_ratio,
        "expert_name": expert_name.strip(),
        "pairwise_matrix": pairwise_matrix,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }

    AHP_WEIGHTS_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    st.session_state["ahp_weights"] = weights
    st.session_state["ahp_consistency_ratio"] = consistency_ratio
    return AHP_WEIGHTS_PATH


def load_ahp_weights() -> dict[str, Any] | None:
    """Load saved AHP weights from disk if available."""
    if not AHP_WEIGHTS_PATH.exists():
        return None
    try:
        return json.loads(AHP_WEIGHTS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def ensure_ahp_weights_loaded() -> dict[str, float] | None:
    """Populate st.session_state['ahp_weights'] automatically from saved JSON."""
    if st.session_state.get("ahp_weights"):
        return st.session_state["ahp_weights"]

    data = load_ahp_weights()
    if data and isinstance(data.get("weights"), dict):
        st.session_state["ahp_weights"] = data["weights"]
        st.session_state["ahp_consistency_ratio"] = data.get("consistency_ratio")
        return data["weights"]

    return None