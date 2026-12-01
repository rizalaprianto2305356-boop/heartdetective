"""
============================================================
Heart Detective
------------------------------------------------------------
File    : ecg_predictor.py
Version : 2.0.0

Description
-----------
Internal ECG prediction service using the trained CNN-LSTM model.
The prediction result is intended for the assessment engine and
must not be exposed directly as a learner-facing hint.
============================================================
"""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import tensorflow as tf
import streamlit as st


@st.cache_resource(show_spinner=False)
def _load_predictor(model_path: str, encoder_path: str):
    """Load the model and encoder once per Streamlit session/process."""
    return ECGPredictor(
        model_path=Path(model_path),
        encoder_path=Path(encoder_path),
    )


class ECGPredictor:
    """Run ECG prediction using the trained CNN-LSTM model."""

    def __init__(self, model_path: Path, encoder_path: Path) -> None:
        self.model = tf.keras.models.load_model(model_path)
        self.encoder = joblib.load(encoder_path)

    def predict(self, signal: np.ndarray) -> dict:
        """Predict ECG class from a 360-sample one-dimensional signal."""
        signal = np.asarray(signal, dtype=np.float32)

        if signal.ndim != 1:
            raise ValueError(
                f"ECG harus 1-dimensional. Shape diterima: {signal.shape}"
            )

        if signal.shape[0] != 360:
            raise ValueError(
                f"Model membutuhkan 360 sampel ECG. Diterima: {signal.shape[0]}"
            )

        x = signal.reshape(1, 360, 1)
        probabilities = self.model.predict(x, verbose=0)[0]
        class_index = int(np.argmax(probabilities))
        confidence = float(probabilities[class_index])

        label = str(self.encoder.inverse_transform([class_index])[0])
        diagnosis_map = {"N": "Normal", "V": "PVC"}

        return {
            "class_index": class_index,
            "label": label,
            "diagnosis": diagnosis_map.get(label, label),
            "confidence": confidence,
            "probabilities": probabilities.tolist(),
        }


def predict_ecg(signal: np.ndarray) -> dict:
    """Predict ECG using cached model resources."""
    predictor = _load_predictor(
        "assets/ml/ecg_arrhythmia_model.keras",
        "assets/ml/label_encoder.pkl",
    )
    return predictor.predict(signal)
