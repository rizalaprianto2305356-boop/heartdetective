from __future__ import annotations

import csv
import json
import random
from pathlib import Path

CASES_DIR = Path("cases")
OUTPUT_CSV = Path("data/nlp/reasoning_dataset.csv")


def _extract_case_facts(data: dict) -> dict:
    clinical = data.get("clinical", {})
    vitals = clinical.get("vital_signs", {})
    assessment = data.get("assessment", {})
    ref = assessment.get("reference", {})
    ecg_fields = (
        assessment.get("rubric", {})
        .get("ecg_interpretation", {})
        .get("fields", {})
    )

    complaints = clinical.get("chief_complaint", ["keluhan jantung"])
    exam = clinical.get("physical_exam", ["pemeriksaan fisik jantung"])

    return {
        "case_id": data.get("id", "case000"),
        "complaint_1": complaints[0] if len(complaints) > 0 else "jantung berdebar",
        "complaint_2": complaints[1] if len(complaints) > 1 else "cepat lelah",
        "exam_1": exam[0] if len(exam) > 0 else "nadi tidak teratur",
        "bp": vitals.get("blood_pressure", "120/80 mmHg"),
        "hr": vitals.get("heart_rate", 80),
        "spo2": vitals.get("spo2", 98),
        "rhythm": ecg_fields.get("rhythm", {}).get("expected", "Teratur"),
        "p_wave": ecg_fields.get("p_wave", {}).get("expected", "Normal"),
        "qrs": ecg_fields.get("qrs", {}).get("expected", "Sempit / Normal"),
        "premature": ecg_fields.get("premature_beat", {}).get("expected", "Tidak ada denyut prematur"),
        "diagnosis": ref.get("diagnosis", "Normal Sinus Rhythm (NSR)"),
        "decision": ref.get("clinical_decision", "Observasi & edukasi gaya hidup"),
    }


def _build_d2_samples(f: dict) -> list[tuple[int, str]]:
    """Hasilkan variasi catatan interpretasi terkalibrasi skor 0-4 untuk D2."""
    rhythm = f["rhythm"].lower()
    p_wave = f["p_wave"].lower()
    qrs = f["qrs"].lower()
    prem = f["premature"].lower()

    return [
        (0, "Tidak tahu cara membaca grafik garisnya."),
        (0, "asdfg tes catatan ecg."),
        (1, f"Iramanya {rhythm}."),
        (1, f"Gelombang QRS tampak {qrs}."),
        (2, f"Pada strip EKG terlihat irama {rhythm} dengan gelombang P {p_wave}."),
        (2, f"Kompleks QRS {qrs} dan status denyut prematur: {prem}."),
        (3, f"Hasil pembacaan EKG menunjukkan irama {rhythm}, gelombang P {p_wave}, serta kompleks QRS {qrs}."),
        (3, f"Pada rekaman Lead II tampak irama {rhythm}, status denyut prematur {prem}, dan durasi QRS {qrs}."),
        (4, f"Interpretasi sistematis EKG Lead II (25 mm/s, 10 mm/mV): irama {rhythm}, gelombang P {p_wave}, kompleks QRS {qrs}, dan denyut prematur ({prem}), yang mengarah pada {f['diagnosis']}."),
        (4, f"Analisis gelombang EKG memperlihatkan irama {rhythm} dengan morfologi P {p_wave}, lebar kompleks QRS {qrs}, serta temuan denyut prematur {prem} sesuai pola {f['diagnosis']}."),
    ]


def _build_d4_samples(f: dict) -> list[tuple[int, str]]:
    """Hasilkan variasi jawaban terkalibrasi skor 0-4 untuk D4 (Diagnostic Reasoning)."""
    diag = f["diagnosis"]
    c1 = f["complaint_1"].lower()
    c2 = f["complaint_2"].lower()
    rhythm = f["rhythm"].lower()
    p_wave = f["p_wave"].lower()
    qrs = f["qrs"].lower()
    prem = f["premature"].lower()

    return [
        (0, "Tidak tahu dok, mungkin pasien cuma kurang istirahat atau masuk angin biasa."),
        (0, "asdfghjkl tes jawaban dulu lanjut halaman berikutnya."),
        (0, "Pasien mengalami patah tulang kaki dan gangguan pendengaran sehingga perlu rontgen."),
        (0, "Semua hasil pemeriksaan normal tanpa keluhan apa pun, tidak ada masalah medis."),
        (1, f"Karena pasien mengeluh {c1}."),
        (1, f"Saya memilih {diag} saja karena terlihat dari keluhan pasien."),
        (1, f"Pada rekam EKG terlihat irama {rhythm}."),
        (1, f"Tekanan darah pasien {f['bp']} dengan denyut nadi {f['hr']} kali per menit."),
        (2, f"Pasien datang dengan keluhan {c1} dan pada pemeriksaan EKG ditemukan irama {rhythm} yang mengarah ke gangguan irama jantung."),
        (2, f"Berdasarkan keluhan {c1} serta tanda vital HR {f['hr']} x/menit, kondisi ini berhubungan dengan {diag}."),
        (2, f"Rekaman EKG menunjukkan gelombang P {p_wave} dan kompleks QRS {qrs}, sehingga sesuai dengan {diag}."),
        (2, f"Keluhan {c1} dan hasil fisik {f['exam_1'].lower()} mendukung adanya {diag}."),
        (3, f"Keluhan {c1} disertai {c2} dan tanda vital TD {f['bp']}, HR {f['hr']} bpm mendukung {diag}, karena pada EKG tampak irama {rhythm} dengan gelombang P {p_wave} serta kompleks QRS {qrs}."),
        (3, f"Berdasarkan anamnesis ({c1}) dan pemeriksaan fisik ({f['exam_1'].lower()}), interpretasi EKG memperlihatkan irama {rhythm}, karakteristik {prem}, dan QRS {qrs} yang secara konsisten mengarah pada {diag}."),
        (3, f"Temuan klinis berupa {c1} dengan frekuensi nadi {f['hr']} x/menit berhubungan erat dengan gambaran EKG ({rhythm}, gelombang P {p_wave}), sehingga menegakkan diagnosis {diag}."),
        (4, f"Diagnosis {diag} ditegakkan secara komprehensif karena keluhan utama berupa {c1} dan {c2} selaras dengan temuan fisik ({f['exam_1'].lower()}) serta status vital TD {f['bp']}, HR {f['hr']} x/menit, SpO2 {f['spo2']}%. Pada rekaman EKG Lead II didapatkan irama {rhythm}, morfologi gelombang P {p_wave}, kompleks QRS {qrs}, dan status denyut prematur ({prem}), yang membedakannya secara tegas dari diagnosis banding aritmia fokus impuls lainnya."),
        (4, f"Integrasi data klinis menunjukkan pasien mengalami {c1} dengan profil hemodinamik TD {f['bp']} dan HR {f['hr']} bpm. Analisis gelombang EKG mengonfirmasi irama {rhythm} dengan karakteristik gelombang P {p_wave} serta durasi QRS {qrs} ({prem}), sehingga sangat mendukung {diag} dan menyingkirkan kemungkinan gangguan pembentukan impuls dari lokasi anatomis lain."),
    ]


def _build_d6_samples(f: dict) -> list[tuple[int, str]]:
    """Hasilkan variasi jawaban terkalibrasi skor 0-4 untuk D6 (Decision Reasoning)."""
    diag = f["diagnosis"]
    dec = f["decision"]
    c1 = f["complaint_1"].lower()

    return [
        (0, "Langsung berikan antibiotik dosis tinggi dan obat maag supaya pasien cepat pulang."),
        (0, "Belum tahu tindakannya apa, ikuti saja pilihan yang tersedia."),
        (0, "Pasien tidak perlu dievaluasi lebih lanjut karena pasti sembuh sendiri tanpa pemantauan."),
        (0, "qwerty tidak ada alasan khusus."),
        (1, f"Karena tindakan {dec.lower()} adalah prosedur standar untuk pasien."),
        (1, f"Supaya pasien cepat sembuh dari {diag}."),
        (1, f"Karena pasien mengeluh {c1}."),
        (1, "Untuk mencegah komplikasi lebih lanjut pada pasien."),
        (2, f"Mengingat pasien terdiagnosis {diag} dengan keluhan {c1}, maka dipilih rencana {dec.lower()}."),
        (2, f"Berdasarkan tekanan darah {f['bp']} dan HR {f['hr']} bpm, pasien memerlukan {dec.lower()}."),
        (2, f"Karena pada EKG ditemukan {diag}, dokter perlu melakukan {dec.lower()}."),
        (2, f"Keluhan {c1} dan temuan {f['exam_1'].lower()} mendasari pemilihan {dec.lower()}."),
        (3, f"Pada pasien dengan {diag} dan keluhan {c1}, penilaian tanda vital (TD {f['bp']}, HR {f['hr']} x/menit, SpO2 {f['spo2']}%) menunjukkan status hemodinamik yang mendasari pilihan {dec.lower()} secara tepat dan aman."),
        (3, f"Rencana {dec.lower()} dipilih karena diagnosis {diag} disertai temuan klinis {f['exam_1'].lower()} dan frekuensi nadi {f['hr']} bpm memerlukan tatalaksana yang sesuai tingkat risiko aritmia pasien."),
        (3, f"Berdasarkan integrasi diagnosis {diag}, keluhan {c1}, serta kondisi vital TD {f['bp']}, keputusan {dec.lower()} merupakan langkah klinis paling rasional untuk menjaga keselamatan pasien."),
        (4, f"Keputusan {dec.lower()} merupakan tatalaksana paling tepat dan aman berdasarkan stratifikasi risiko klinis pasien. Diagnosis {diag} yang dikonfirmasi oleh keluhan {c1}, temuan fisik ({f['exam_1'].lower()}), serta parameter hemodinamik (TD {f['bp']}, HR {f['hr']} x/menit, SpO2 {f['spo2']}%) menuntut penanganan terarah untuk mengendalikan faktor pencetus, mencegah perburukan aritmia, dan menjamin keselamatan pasien sesuai kewenangan klinis."),
        (4, f"Dengan mempertimbangkan diagnosis {diag}, perjalanan keluhan ({c1}), serta stabilitas tanda vital (TD {f['bp']}, HR {f['hr']} bpm, SpO2 {f['spo2']}%), pilihan {dec.lower()} memberikan keseimbangan optimal antara efektivitas klinis dan keamanan pasien dibandingkan opsi observasi pasif maupun intervensi yang tidak sesuai indikasi."),
    ]


def main() -> None:
    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    rows: list[dict[str, str | int]] = []

    for case_file in sorted(CASES_DIR.glob("*/case.json")):
        data = json.loads(case_file.read_text(encoding="utf-8"))
        facts = _extract_case_facts(data)

        for score, text in _build_d2_samples(facts):
            rows.append(
                {
                    "case_id": facts["case_id"],
                    "domain": "D2",
                    "diagnosis_ref": facts["diagnosis"],
                    "decision_ref": facts["decision"],
                    "response_text": text,
                    "score": score,
                }
            )

        for score, text in _build_d4_samples(facts):
            rows.append(
                {
                    "case_id": facts["case_id"],
                    "domain": "D4",
                    "diagnosis_ref": facts["diagnosis"],
                    "decision_ref": facts["decision"],
                    "response_text": text,
                    "score": score,
                }
            )

        for score, text in _build_d6_samples(facts):
            rows.append(
                {
                    "case_id": facts["case_id"],
                    "domain": "D6",
                    "diagnosis_ref": facts["diagnosis"],
                    "decision_ref": facts["decision"],
                    "response_text": text,
                    "score": score,
                }
            )

    rng.shuffle(rows)

    with OUTPUT_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "case_id",
                "domain",
                "diagnosis_ref",
                "decision_ref",
                "response_text",
                "score",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"✅ Dataset NLP berhasil dibuat: {OUTPUT_CSV} ({len(rows)} sampel berlabel skor 0-4 untuk D2, D4, dan D6).")


if __name__ == "__main__":
    main()