"""
==========================================
Heart Detective
CNN-LSTM ECG Predictor
==========================================

Author  : Rizal Aprianto
Model   : CNN-LSTM
Dataset : MIT-BIH Arrhythmia Database

==========================================
"""

import numpy as np
import joblib

from tensorflow.keras.models import load_model  # pyright: ignore[reportMissingModuleSource]


class ECGEngine:

    def __init__(self, model_path, encoder_path):

        self.model = load_model(model_path)

        self.encoder = joblib.load(encoder_path)

        print("✅ CNN-LSTM Model Loaded")

        print("✅ Label Encoder Loaded")

    def predict(self, ecg_signal):

        """
        Predict one ECG beat.

        Parameters
        ----------

        ecg_signal : ndarray

            Shape (360,1)

        Returns

        -------

        dict
        """

        sample = np.expand_dims(ecg_signal, axis=0)

        prediction = self.model.predict(

            sample,

            verbose=0

        )

        class_index = np.argmax(prediction)

        label = self.encoder.classes_[class_index]

        confidence = float(np.max(prediction) * 100)

        probabilities = {

            cls: float(prob * 100)

            for cls, prob in zip(

                self.encoder.classes_,

                prediction[0]

            )

        }

        return {

            "prediction": label,

            "class_index": int(class_index),

            "confidence": round(confidence,2),

            "probabilities": probabilities

        }