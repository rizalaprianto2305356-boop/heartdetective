from pathlib import Path

import numpy as np
import wfdb


class ECGGenerator:

    def __init__(self, mitbih_path):

        self.dataset_path = Path(mitbih_path)

    def generate(
        self,
        record,
        beat_index,
        output_file,
        window=187
    ):

        record_path = self.dataset_path / record

        signal, fields = wfdb.rdsamp(str(record_path))

        signal = signal[:, 0]

        half = window // 2

        start = beat_index - half
        end = beat_index + half

        if start < 0 or end >= len(signal):

            raise ValueError(
                "Beat berada di luar batas sinyal."
            )

        beat = signal[start:end]

        beat = beat.astype(np.float32)

        beat = (beat - beat.min()) / (
            beat.max() - beat.min()
        )

        np.save(output_file, beat)

        print("=" * 40)
        print("ECG BERHASIL DIBUAT")
        print(f"Record : {record}")
        print(f"Beat   : {beat_index}")
        print(f"Saved  : {output_file}")
        print("=" * 40)