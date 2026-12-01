from __future__ import annotations

import csv
from pathlib import Path

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.metrics import accuracy_score, cohen_kappa_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline

DATASET_CSV = Path("data/nlp/reasoning_dataset.csv")
MODEL_OUT = Path("assets/ml/reasoning_nlp_model.joblib")


def load_dataset(csv_path: Path) -> tuple[list[str], np.ndarray]:
    texts: list[str] = []
    scores: list[int] = []
    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Gabungkan tag domain agar model membedakan konteks D4 vs D6
            tagged_text = f"[{row['domain']}] {row['response_text'].strip()}"
            texts.append(tagged_text)
            scores.append(int(row["score"]))
    return texts, np.array(scores, dtype=np.float32)


def build_pipeline() -> Pipeline:
    features = FeatureUnion(
        [
            (
                "word_tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    min_df=1,
                    max_features=4000,
                    sublinear_tf=True,
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=2,
                    max_features=4000,
                    sublinear_tf=True,
                ),
            ),
        ]
    )
    return Pipeline(
        [
            ("features", features),
            ("regressor", Ridge(alpha=1.0, random_state=42)),
        ]
    )


def main() -> None:
    if not DATASET_CSV.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan di {DATASET_CSV}. Jalankan generate_nlp_dataset.py terlebih dahulu."
        )

    texts, y = load_dataset(DATASET_CSV)

    X_train, X_test, y_train, y_test = train_test_split(
        texts,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y.astype(int),
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    raw_preds = pipeline.predict(X_test)
    clipped_preds = np.clip(np.round(raw_preds), 0, 4).astype(int)
    y_test_int = y_test.astype(int)

    acc = accuracy_score(y_test_int, clipped_preds)
    mae = mean_absolute_error(y_test_int, raw_preds)
    qwk = cohen_kappa_score(y_test_int, clipped_preds, weights="quadratic")

    print("=" * 55)
    print("HASIL EVALUASI MODEL NLP REASONING SCORER (D4 & D6)")
    print("=" * 55)
    print(f"Total Sampel            : {len(texts)} (Train: {len(X_train)}, Test: {len(X_test)})")
    print(f"Exact Accuracy          : {acc * 100:.2f}%")
    print(f"Mean Absolute Error     : {mae:.4f}")
    print(f"Quadratic Weighted Kappa: {qwk:.4f}")
    print("=" * 55)

    # Latih ulang pada 100% dataset sebelum disimpan untuk produksi
    pipeline.fit(texts, y)

    MODEL_OUT.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "pipeline": pipeline,
            "metrics": {
                "exact_accuracy": round(float(acc), 4),
                "mae": round(float(mae), 4),
                "qwk": round(float(qwk), 4),
                "n_samples": len(texts),
            },
        },
        MODEL_OUT,
    )
    print(f"✅ Model NLP tersimpan di: {MODEL_OUT}")


if __name__ == "__main__":
    main()