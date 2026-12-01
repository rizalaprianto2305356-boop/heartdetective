from modules.ecg_engine import ECGEngine
import numpy as np

MODEL_PATH = "models/ecg_arrhythmia_model.keras"
ENCODER_PATH = "models/label_encoder.pkl"

# Membuat object ECG Engine
engine = ECGEngine(
    model_path=MODEL_PATH,
    encoder_path=ENCODER_PATH
)

print("====================================")
print("ECG ENGINE BERHASIL DIMUAT")
print("====================================")

# Dummy ECG (sementara)
dummy_ecg = np.random.rand(360,1)

hasil = engine.predict(dummy_ecg)

print("\nHASIL PREDIKSI")
print("-------------------------")

print("Prediction :", hasil["prediction"])
print("Confidence :", hasil["confidence"])

print("\nProbability")

for label, prob in hasil["probabilities"].items():
    print(f"{label} : {prob:.2f}%")