from pathlib import Path
from collections import Counter

import numpy as np
import wfdb
import matplotlib.pyplot as plt


class CaseBuilder:

    def __init__(self, dataset_path):

        self.dataset_path = Path(dataset_path)

    # ======================================================
    # LOAD RECORD
    # ======================================================

    def load_record(self, record):

        record_path = self.dataset_path / record

        signal, fields = wfdb.rdsamp(str(record_path))
        annotation = wfdb.rdann(str(record_path), "atr")

        return signal[:, 0], annotation

    # ======================================================
    # DISTRIBUTION
    # ======================================================

    def show_statistics(self, annotation):

        counter = Counter(annotation.symbol)

        print("\n" + "=" * 60)
        print("ANNOTATION DISTRIBUTION")
        print("=" * 60)

        for symbol, total in sorted(counter.items()):

            print(f"{symbol:>3} : {total}")

        print("=" * 60)

    # ======================================================
    # LIST BEATS
    # ======================================================

    def list_symbol(self, annotation, symbol):

        samples = []

        print("\n" + "=" * 60)
        print(f"LIST OF [{symbol}] BEATS")
        print("=" * 60)

        for sample, sym in zip(annotation.sample,
                               annotation.symbol):

            if sym == symbol:
                samples.append(sample)

        for i, sample in enumerate(samples):

            print(f"{i+1:4d}. Sample : {sample}")

        print("=" * 60)

        return samples

    # ======================================================
    # EXTRACT ECG
    # ======================================================

    def extract_beat(
        self,
        signal,
        sample,
        window=187
    ):

        half = window // 2

        start = sample - half
        end = sample + half + 1

        beat = signal[start:end]

        beat = beat.astype(np.float32)

        return beat

    # ======================================================
    # NORMALIZATION
    # ======================================================

    def normalize(self, beat):

        beat = (beat - beat.min()) / (
            beat.max() - beat.min()
        )

        return beat

    # ======================================================
    # ECG PREVIEW
    # ======================================================

    def preview(self, beat):

        plt.figure(figsize=(12,4))

        plt.plot(beat,
                 linewidth=2)

        center = len(beat)//2

        plt.scatter(center,
                    beat[center],
                    s=80,
                    marker="o")

        plt.axvline(center,
                    linestyle="--")

        plt.title("ECG Preview")

        plt.xlabel("Sample")

        plt.ylabel("Normalized Amplitude")

        plt.grid(True)

        plt.show()

    # ======================================================
    # SAVE ECG
    # ======================================================

    def save_case(
        self,
        beat,
        output_path
    ):

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        np.save(output_path,
                beat)

        print("\n" + "="*60)

        print("ECG BERHASIL DISIMPAN")

        print(output_path)

        print("="*60)

# ======================================================
# MAIN
# ======================================================

if __name__ == "__main__":

    PROJECT_ROOT = Path(__file__).resolve().parent.parent

    DATASET = PROJECT_ROOT / "dataset" / "mit-bih-arrhythmia-database-1.0.0"

    builder = CaseBuilder(DATASET)

    print("="*60)
    print(" HEART DETECTIVE - CASE BUILDER ")
    print("="*60)

    record = input("\nRecord : ")

    signal, annotation = builder.load_record(record)

    builder.show_statistics(annotation)

    symbol = input("\nPilih Beat (N/V): ").upper()

    samples = builder.list_symbol(annotation,
                                  symbol)

    choice = int(input("\nNomor Beat : "))

    sample = samples[choice-1]

    beat = builder.extract_beat(
        signal,
        sample
    )

    beat = builder.normalize(
        beat
    )

    builder.preview(
        beat
    )

    save = input("\nGunakan ECG ini? (Y/N): ").upper()

    if save != "Y":

        print("Dibatalkan.")

        exit()

    case_name = input(
        "\nNama Case (contoh CASE001): "
    ).upper()

    output = (
        PROJECT_ROOT
        / "cases"
        / case_name.lower()
        / "ecg.npy"
    )

    builder.save_case(
        beat,
        output
    )

    print("\nSelesai.")