from __future__ import annotations

import json
from pathlib import Path

CASES_DIR = Path("cases")

# Pemetaan label lama -> label opsi baru yang selaras dengan views/
DIAGNOSIS_MAP = {
    "PVC": "Premature Ventricular Contraction (PVC / VES)",
    "Normal": "Normal Sinus Rhythm (NSR)",
    "AF": "Atrial Fibrillation (AF)",
    "Atrial Fibrillation (AF)": "Atrial Fibrillation (AF)",
    "Tachycardia": "Sinus Tachycardia",
    "Bradycardia": "Sinus Bradycardia",
}

DECISION_MAP = {
    "Observasi": "Observasi & edukasi gaya hidup (tanpa terapi farmakologis segera)",
    "Rujuk": "Rujuk ke Dokter Spesialis Jantung (Sp.JP) untuk evaluasi Holter monitoring",
    "Tindakan segera": "Tatalaksana emergensi / protokol ACLS & kardioversi/defibrilasi segera",
}

RHYTHM_MAP = {
    "Regular": "Teratur (Regular)",
    "Irregular": "Tidak teratur — terdapat denyut prematur (Irregular with premature beats)",
}

QRS_MAP = {
    "Narrow": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
    "Wide": "Melebar (> 0,12 detik / > 3 kotak kecil) hanya pada denyut prematur",
}

PREMATURE_MAP = {
    "Present": "Ada — Ventrikel Ekstrasistol (VES/PVC) tunggal / sporadis",
    "Absent": "Tidak ada denyut prematur",
}

P_WAVE_MAP = {
    "Present": "Normal (positif di Lead II, selalu diikuti QRS)",
    "Absent": "Tidak tampak sebelum denyut prematur tertentu",
}

DISTRACTORS_D1 = {
    "information": [
        "Riwayat imunisasi masa kecil",
        "Golongan darah dan rhesus",
        "Riwayat alergi kosmetik",
    ],
    "investigation": [
        "Foto Rontgen Pedis (Kaki)",
        "Tes Fungsi Hati (SGOT/SGPT)",
        "Audiometri Nada Murni",
        "USG Abdomen",
    ],
    "cues": [
        "Tidak ada riwayat trauma kepala",
        "Bising usus normal pada auskultasi abdomen",
        "Refleks pupil isokor (+/+)",
        "Tidak ditemukan edema pada ekstremitas atas",
    ],
}


def sync_all_cases() -> None:
    updated = 0
    for case_file in sorted(CASES_DIR.glob("*/case.json")):
        data = json.loads(case_file.read_text(encoding="utf-8"))
        assessment = data.setdefault("assessment", {})
        reference = assessment.setdefault("reference", {})
        rubric = assessment.setdefault("rubric", {})

        # 1. Sinkronkan Diagnosis (D3) & Clinical Decision (D5)
        old_diag = reference.get("diagnosis", "")
        if old_diag in DIAGNOSIS_MAP:
            reference["diagnosis"] = DIAGNOSIS_MAP[old_diag]

        old_dec = reference.get("clinical_decision", "")
        if old_dec in DECISION_MAP:
            reference["clinical_decision"] = DECISION_MAP[old_dec]

        is_pvc = "PVC" in reference.get("diagnosis", "") or "Ventricular" in reference.get("diagnosis", "")

        # 2. Sinkronkan D1 expected & distractors
        clin_info = rubric.setdefault("clinical_information", {})
        clin_info["expected_information"] = [
            "Keluhan utama",
            "Riwayat kejadian",
            "Kondisi umum",
            "Vital signs",
        ]
        clin_info["expected_investigations"] = data.get("investigations", {}).get(
            "available", ["Medical History", "Vital Sign", "ECG"]
        )
        clin_info["distractors"] = DISTRACTORS_D1

        # 3. Sinkronkan D2 ECG fields
        ecg_interp = rubric.setdefault("ecg_interpretation", {})
        fields = ecg_interp.setdefault("fields", {})

        if "rhythm" in fields:
            exp = fields["rhythm"].get("expected", "")
            fields["rhythm"]["expected"] = RHYTHM_MAP.get(exp, exp)

        if "qrs" in fields:
            exp = fields["qrs"].get("expected", "")
            fields["qrs"]["expected"] = QRS_MAP.get(exp, exp)

        if "premature_beat" in fields:
            exp = fields["premature_beat"].get("expected", "")
            fields["premature_beat"]["expected"] = PREMATURE_MAP.get(exp, exp)

        # Selaraskan key p_wave agar sama dengan payload views/ecg.py
        old_p = fields.pop("p_wave_before_premature", fields.get("p_wave", {}))
        exp_p = old_p.get("expected", "Absent" if is_pvc else "Present")
        fields["p_wave"] = {
            "expected": P_WAVE_MAP.get(exp_p, exp_p),
            "label": "Gelombang P",
        }

        fields["overall_interpretation"] = {
            "expected": (
                "Aritmia Fokus Ventrikel (VES/PVC / Ventrikel Takikardi)"
                if is_pvc
                else "Irama Sinus Normal (Normal Sinus Rhythm)"
            ),
            "label": "Kesimpulan Irama / Fokus Impuls",
        }

        case_file.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        updated += 1

    print(f"Selesai menyinkronkan {updated} file kasus di {CASES_DIR}.")


if __name__ == "__main__":
    sync_all_cases()