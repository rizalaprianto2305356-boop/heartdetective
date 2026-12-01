from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import wfdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_ROOT / "dataset" / "mit-bih-arrhythmia-database-1.0.0"
CASES_DIR = PROJECT_ROOT / "cases"
PATIENTS_DIR = PROJECT_ROOT / "data" / "patients"
SAMPLING_RATE = 360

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

# ==========================================================
# KONFIGURASI PROFIL PASIEN 2 - 10
# ==========================================================

NEW_PATIENTS = [
    {
        "id": "patient002",
        "name": "Ibu Siti",
        "age": 58,
        "gender": "Perempuan",
        "occupation": "Guru SD",
        "avatar": "patient002.png",
        "description": "Seorang guru sekolah dasar dengan riwayat hipertensi dan diabetes melitus tipe 2 yang sedang menjalani penyesuaian obat.",
        "personality": "Kooperatif",
        "history": ["Hipertensi", "Diabetes Melitus Tipe 2"],
    },
    {
        "id": "patient003",
        "name": "Pak Budi",
        "age": 64,
        "gender": "Laki-laki",
        "occupation": "Pensiunan Teknisi",
        "avatar": "patient003.png",
        "description": "Memiliki riwayat penyakit jantung koroner dan sering mengalami berdebar saat kelelahan fisik.",
        "personality": "Serius",
        "history": ["Penyakit Jantung Koroner", "Dislipidemia"],
    },
    {
        "id": "patient004",
        "name": "Mbak Rina",
        "age": 24,
        "gender": "Perempuan",
        "occupation": "Mahasiswi",
        "avatar": "patient004.png",
        "description": "Mahasiswi tingkat akhir yang sering begadang mengerjakan tugas sambil mengonsumsi kopi dalam jumlah banyak.",
        "personality": "Cemas",
        "history": ["Konsumsi kafein tinggi", "Kurang tidur"],
    },
    {
        "id": "patient005",
        "name": "Pak Hendra",
        "age": 68,
        "gender": "Laki-laki",
        "occupation": "Pedagang",
        "avatar": "patient005.png",
        "description": "Memiliki riwayat gangguan katup mitral dan kontrol rutin untuk memantau irama jantungnya.",
        "personality": "Ramah",
        "history": ["Penyakit Katup Mitral", "Hipertensi"],
    },
    {
        "id": "patient006",
        "name": "Bu Ratna",
        "age": 45,
        "gender": "Perempuan",
        "occupation": "Pegawai Bank",
        "avatar": "patient006.png",
        "description": "Mengalami episode jantung berdebar mendadak saat tekanan pekerjaan meningkat.",
        "personality": "Tegas",
        "history": ["Riwayat palpitasi berulang"],
    },
    {
        "id": "patient007",
        "name": "Pak Slamet",
        "age": 70,
        "gender": "Laki-laki",
        "occupation": "Pensiunan Guru Olahraga",
        "avatar": "patient007.png",
        "description": "Mantan guru olahraga yang mengeluh kepala terasa ringan dan denyut nadi melambat.",
        "personality": "Tenang",
        "history": ["Bradikardia simptomatik"],
    },
    {
        "id": "patient008",
        "name": "Mas Dimas",
        "age": 32,
        "gender": "Laki-laki",
        "occupation": "Desainer Grafis",
        "avatar": "patient008.png",
        "description": "Pekerja kreatif dengan jam kerja tidak teratur yang mengeluhkan sensasi detak jantung meloncat.",
        "personality": "Santai",
        "history": ["Stres kerja", "Merokok"],
    },
    {
        "id": "patient009",
        "name": "Bu Endang",
        "age": 62,
        "gender": "Perempuan",
        "occupation": "Ibu Rumah Tangga",
        "avatar": "patient009.png",
        "description": "Mengeluhkan napas terasa pendek dan dada berdebar terutama saat naik tangga.",
        "personality": "Sabar",
        "history": ["Hipertensi kronis", "Pembesaran atrium"],
    },
    {
        "id": "patient010",
        "name": "Pak Darmawan",
        "age": 66,
        "gender": "Laki-laki",
        "occupation": "Wiraswasta",
        "avatar": "patient010.png",
        "description": "Pasien evaluasi komprehensif kardiologi dengan riwayat aritmia ventrikel berulang.",
        "personality": "Kritis",
        "history": ["Kardiomiopati iskemik", "Hipertensi"],
    },
]

# ==========================================================
# SPESIFIKASI 29 KASUS BARU (case002 - case030)
# ==========================================================

CASE_SPECS = [
    # --- Patient 001 (Kakek Purno): case001 sudah ada, lanjut case002 & case003 ---
    {
        "case_id": "case002", "patient_id": "patient001", "visit_num": 2, "difficulty": "Easy",
        "title": "Kontrol Setelah Terapi", "est_time": 4,
        "record": "100", "symbol": "N", "occ": 3,
        "bp": "128/80 mmHg", "hr": 74, "rr": 18, "temp": 36.6, "spo2": 98,
        "complaints": ["Kontrol rutin pasca terapi aritmia & hipertensi", "Tidak ada keluhan jantung berdebar"],
        "obs": ["Sadar penuh", "Kooperatif", "Tampak tenang dan bugar"],
        "exam": ["Akral hangat", "Tidak ada edema tungkai", "Bunyi jantung S1 S2 reguler"],
        "diagnosis": "Normal Sinus Rhythm (NSR)",
        "decision": "Observasi & edukasi gaya hidup (tanpa terapi farmakologis segera)",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Irama Sinus Normal (Normal Sinus Rhythm)",
        "terms": ["normal", "sinus", "teratur", "reguler", "gelombang p", "qrs sempit", "terkontrol"],
    },
    {
        "case_id": "case003", "patient_id": "patient001", "visit_num": 3, "difficulty": "Hard",
        "title": "Kambuh Karena Lalai Obat", "est_time": 7,
        "record": "119", "symbol": "V", "occ": 5,
        "bp": "172/104 mmHg", "hr": 108, "rr": 24, "temp": 36.7, "spo2": 95,
        "complaints": ["Jantung berdebar hebat berulang", "Pusing setelah menghentikan obat sendiri", "Sesak napas ringan"],
        "obs": ["Sadar penuh", "Tampak gelisah dan lemas"],
        "exam": ["Akral hangat", "Tidak ada edema tungkai", "Nadi tidak teratur dengan denyut prematur berpola"],
        "diagnosis": "Premature Ventricular Contraction (PVC / VES)",
        "decision": "Pemberian terapi antiaritmia / beta-blocker & pemeriksaan ekokardiografi",
        "rhythm": "Tidak teratur — terdapat denyut prematur (Irregular with premature beats)",
        "p_wave": "Tidak tampak sebelum denyut prematur tertentu",
        "qrs": "Melebar (> 0,12 detik / > 3 kotak kecil) hanya pada denyut prematur",
        "premature": "Ada — Ventrikel Ekstrasistol berpola (Bigemini / Trigemini / Couplet)",
        "overall": "Aritmia Fokus Ventrikel (VES/PVC / Ventrikel Takikardi)",
        "terms": ["pvc", "ves", "bigemini", "prematur", "qrs melebar", "putus obat", "hipertensi"],
    },
    # --- Patient 002 (Ibu Siti) ---
    {
        "case_id": "case004", "patient_id": "patient002", "visit_num": 1, "difficulty": "Easy",
        "title": "Berdebar Saat Demam & Dehidrasi", "est_time": 5,
        "record": "101", "symbol": "N", "occ": 2,
        "bp": "135/85 mmHg", "hr": 116, "rr": 22, "temp": 38.1, "spo2": 97,
        "complaints": ["Jantung berdebar cepat", "Badan terasa hangat dan lemas"],
        "obs": ["Sadar penuh", "Mukosa bibir agak kering"],
        "exam": ["Akral hangat", "Takikardia reguler 116 x/menit tanpa bunyi tambahan"],
        "diagnosis": "Sinus Tachycardia",
        "decision": "Evaluasi faktor pencetus (kafein, stres, elektrolit) & pemantauan rawat jalan",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Nodus SA (Sinus Takikardia / Bradikardia / Sinus Aritmia)",
        "terms": ["sinus takikardia", "hr > 100", "116", "teratur", "demam", "dehidrasi", "qrs sempit"],
    },
    {
        "case_id": "case005", "patient_id": "patient002", "visit_num": 2, "difficulty": "Medium",
        "title": "Detak Terasa Meloncat", "est_time": 6,
        "record": "106", "symbol": "V", "occ": 4,
        "bp": "150/92 mmHg", "hr": 88, "rr": 20, "temp": 36.7, "spo2": 97,
        "complaints": ["Sensasi detak jantung berhenti sejenak lalu menghentak", "Cepat lelah"],
        "obs": ["Sadar penuh", "Kooperatif"],
        "exam": ["Akral hangat", "Terdapat jeda kompensasi pada palpasi nadi radialis"],
        "diagnosis": "Premature Ventricular Contraction (PVC / VES)",
        "decision": "Rujuk ke Dokter Spesialis Jantung (Sp.JP) untuk evaluasi Holter monitoring",
        "rhythm": "Tidak teratur — terdapat denyut prematur (Irregular with premature beats)",
        "p_wave": "Tidak tampak sebelum denyut prematur tertentu",
        "qrs": "Melebar (> 0,12 detik / > 3 kotak kecil) hanya pada denyut prematur",
        "premature": "Ada — Ventrikel Ekstrasistol (VES/PVC) tunggal / sporadis",
        "overall": "Aritmia Fokus Ventrikel (VES/PVC / Ventrikel Takikardi)",
        "terms": ["pvc", "ves", "prematur", "qrs melebar", "jeda", "holter"],
    },
    {
        "case_id": "case006", "patient_id": "patient002", "visit_num": 3, "difficulty": "Easy",
        "title": "Evaluasi Pasca Penyesuaian Obat", "est_time": 4,
        "record": "103", "symbol": "N", "occ": 2,
        "bp": "124/78 mmHg", "hr": 76, "rr": 18, "temp": 36.5, "spo2": 99,
        "complaints": ["Kontrol rutin bulanan", "Keluhan berdebar sudah menghilang"],
        "obs": ["Sadar penuh", "Tampak nyaman"],
        "exam": ["Irama jantung teratur", "Tidak ada edema"],
        "diagnosis": "Normal Sinus Rhythm (NSR)",
        "decision": "Observasi & edukasi gaya hidup (tanpa terapi farmakologis segera)",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Irama Sinus Normal (Normal Sinus Rhythm)",
        "terms": ["normal", "sinus", "teratur", "76", "stabil", "observasi"],
    },
    # --- Patient 003 (Pak Budi) ---
    {
        "case_id": "case007", "patient_id": "patient003", "visit_num": 1, "difficulty": "Easy",
        "title": "Kontrol Awal Pasca Pemasangan Stent", "est_time": 5,
        "record": "105", "symbol": "N", "occ": 2,
        "bp": "130/80 mmHg", "hr": 72, "rr": 18, "temp": 36.6, "spo2": 98,
        "complaints": ["Kontrol rutin jantung koroner", "Tidak ada nyeri dada"],
        "obs": ["Sadar penuh", "Stabil"],
        "exam": ["Bunyi jantung reguler", "Paru vesikuler"],
        "diagnosis": "Normal Sinus Rhythm (NSR)",
        "decision": "Observasi & edukasi gaya hidup (tanpa terapi farmakologis segera)",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Irama Sinus Normal (Normal Sinus Rhythm)",
        "terms": ["normal", "sinus", "teratur", "stabil", "72"],
    },
    {
        "case_id": "case008", "patient_id": "patient003", "visit_num": 2, "difficulty": "Medium",
        "title": "Palpitasi Saat Aktivitas", "est_time": 6,
        "record": "200", "symbol": "V", "occ": 6,
        "bp": "146/90 mmHg", "hr": 98, "rr": 21, "temp": 36.6, "spo2": 96,
        "complaints": ["Jantung berdebar saat berjalan cepat", "Dada terasa tidak nyaman"],
        "obs": ["Sadar penuh", "Sedikit berkeringat"],
        "exam": ["Nadi ireguler dengan denyut ektopik sering"],
        "diagnosis": "Premature Ventricular Contraction (PVC / VES)",
        "decision": "Pemberian terapi antiaritmia / beta-blocker & pemeriksaan ekokardiografi",
        "rhythm": "Tidak teratur — terdapat denyut prematur (Irregular with premature beats)",
        "p_wave": "Tidak tampak sebelum denyut prematur tertentu",
        "qrs": "Melebar (> 0,12 detik / > 3 kotak kecil) hanya pada denyut prematur",
        "premature": "Ada — Ventrikel Ekstrasistol berpola (Bigemini / Trigemini / Couplet)",
        "overall": "Aritmia Fokus Ventrikel (VES/PVC / Ventrikel Takikardi)",
        "terms": ["pvc", "ves", "qrs melebar", "iskemik", "beta-blocker"],
    },
    {
        "case_id": "case009", "patient_id": "patient003", "visit_num": 3, "difficulty": "Hard",
        "title": "Berdebar Cepat & Hampir Pingsan", "est_time": 8,
        "record": "208", "symbol": "V", "occ": 8,
        "bp": "92/60 mmHg", "hr": 164, "rr": 28, "temp": 36.5, "spo2": 92,
        "complaints": ["Jantung berdebar sangat cepat", "Kepala berkunang-kunang hampir pingsan", "Keringat dingin"],
        "obs": ["Tampak pucat", "Gelisah", "Hipotensi"],
        "exam": ["Akral dingin", "Nadi cepat dan lemah 164 x/menit"],
        "diagnosis": "Ventricular Tachycardia (VT)",
        "decision": "Tatalaksana emergensi / protokol ACLS & kardioversi/defibrilasi segera",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Tidak tampak sebelum denyut prematur tertentu",
        "qrs": "Melebar (> 0,12 detik / > 3 kotak kecil) pada seluruh kompleks QRS",
        "premature": "Ada — Ventrikel Ekstrasistol berpola (Bigemini / Trigemini / Couplet)",
        "overall": "Aritmia Fokus Ventrikel (VES/PVC / Ventrikel Takikardi)",
        "terms": ["ventrikel takikardi", "vt", "qrs lebar", "164", "hipotensi", "emergensi", "acls"],
    },
    # --- Patient 004 (Mbak Rina) ---
    {
        "case_id": "case010", "patient_id": "patient004", "visit_num": 1, "difficulty": "Easy",
        "title": "Irama Berubah Saat Menarik Napas", "est_time": 5,
        "record": "112", "symbol": "N", "occ": 2,
        "bp": "112/74 mmHg", "hr": 78, "rr": 18, "temp": 36.6, "spo2": 99,
        "complaints": ["Merasa denyut nadi sedikit cepat saat menarik napas dalam"],
        "obs": ["Sadar penuh", "Tampak sehat"],
        "exam": ["Frekuensi nadi meningkat saat inspirasi dan melambat saat ekspirasi"],
        "diagnosis": "Sinus Arrhythmia",
        "decision": "Observasi & edukasi gaya hidup (tanpa terapi farmakologis segera)",
        "rhythm": "Tidak teratur — mengikuti pola pernapasan (Sinus arrhythmia pattern)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Nodus SA (Sinus Takikardia / Bradikardia / Sinus Aritmia)",
        "terms": ["sinus aritmia", "pernapasan", "inspirasi", "fisiologis", "normal"],
    },
    {
        "case_id": "case011", "patient_id": "patient004", "visit_num": 2, "difficulty": "Medium",
        "title": "Berdebar Setelah Minum 3 Gelas Kopi", "est_time": 6,
        "record": "118", "symbol": "A", "occ": 3,
        "bp": "122/78 mmHg", "hr": 92, "rr": 19, "temp": 36.7, "spo2": 98,
        "complaints": ["Jantung berdebar setelah minum kopi pekat dan begadang"],
        "obs": ["Sadar penuh", "Kooperatif"],
        "exam": ["Terdapat denyut prematur sesekali dengan bunyi jantung S1 tajam"],
        "diagnosis": "Premature Atrial Contraction (PAC / AES)",
        "decision": "Evaluasi faktor pencetus (kafein, stres, elektrolit) & pemantauan rawat jalan",
        "rhythm": "Tidak teratur — terdapat denyut prematur (Irregular with premature beats)",
        "p_wave": "Bentuk berbeda/runcing pada denyut prematur (fokus atrium)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Ada — Atrial Ekstrasistol (AES/PAC) dengan QRS sempit",
        "overall": "Aritmia Fokus Atrium (AF / Atrial Flutter / PAC)",
        "terms": ["pac", "aes", "atrial", "kafein", "qrs sempit", "gelombang p berbeda"],
    },
    {
        "case_id": "case012", "patient_id": "patient004", "visit_num": 3, "difficulty": "Easy",
        "title": "Kontrol Setelah Mengurangi Kafein", "est_time": 4,
        "record": "113", "symbol": "N", "occ": 2,
        "bp": "114/72 mmHg", "hr": 70, "rr": 16, "temp": 36.5, "spo2": 99,
        "complaints": ["Tidak ada keluhan berdebar setelah berhenti minum kopi"],
        "obs": ["Sadar penuh", "Bugar"],
        "exam": ["Nadi reguler 70 x/menit"],
        "diagnosis": "Normal Sinus Rhythm (NSR)",
        "decision": "Observasi & edukasi gaya hidup (tanpa terapi farmakologis segera)",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Irama Sinus Normal (Normal Sinus Rhythm)",
        "terms": ["normal", "sinus", "teratur", "kafein", "70"],
    },
    # --- Patient 005 (Pak Hendra) ---
    {
        "case_id": "case013", "patient_id": "patient005", "visit_num": 1, "difficulty": "Medium",
        "title": "Nadi Sangat Tidak Teratur", "est_time": 6,
        "record": "201", "symbol": "N", "occ": 4,
        "bp": "138/86 mmHg", "hr": 112, "rr": 22, "temp": 36.6, "spo2": 96,
        "complaints": ["Jantung berdebar tidak beraturan", "Cepat lelah saat bekerja"],
        "obs": ["Sadar penuh", "Kooperatif"],
        "exam": ["Defisit nadi antara apeks jantung dan arteri radialis", "Irama ireguler total"],
        "diagnosis": "Atrial Fibrillation (AF)",
        "decision": "Rujuk ke Dokter Spesialis Jantung (Sp.JP) untuk evaluasi Holter monitoring",
        "rhythm": "Sangat tidak teratur tanpa pola (Irregularly irregular)",
        "p_wave": "Tidak dapat diidentifikasi (garis dasar keriting / fibrilasi)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Fokus Atrium (AF / Atrial Flutter / PAC)",
        "terms": ["atrial fibrilasi", "af", "irregularly irregular", "keriting", "tanpa gelombang p"],
    },
    {
        "case_id": "case014", "patient_id": "patient005", "visit_num": 2, "difficulty": "Hard",
        "title": "AF dengan Respon Ventrikel Cepat", "est_time": 7,
        "record": "203", "symbol": "N", "occ": 5,
        "bp": "148/94 mmHg", "hr": 138, "rr": 25, "temp": 36.7, "spo2": 94,
        "complaints": ["Berdebar sangat cepat disertai sesak napas ringan"],
        "obs": ["Tampak lelah", "Napas sedikit cepat"],
        "exam": ["Irama jantung sangat tidak teratur 138 x/menit"],
        "diagnosis": "Atrial Fibrillation (AF)",
        "decision": "Pemberian terapi antiaritmia / beta-blocker & pemeriksaan ekokardiografi",
        "rhythm": "Sangat tidak teratur tanpa pola (Irregularly irregular)",
        "p_wave": "Tidak dapat diidentifikasi (garis dasar keriting / fibrilasi)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Fokus Atrium (AF / Atrial Flutter / PAC)",
        "terms": ["atrial fibrilasi", "af", "rvr", "138", "irregularly irregular", "beta-blocker"],
    },
    {
        "case_id": "case015", "patient_id": "patient005", "visit_num": 3, "difficulty": "Medium",
        "title": "Kontrol Rate Control AF", "est_time": 5,
        "record": "210", "symbol": "N", "occ": 3,
        "bp": "126/80 mmHg", "hr": 82, "rr": 18, "temp": 36.5, "spo2": 97,
        "complaints": ["Sesak berkurang banyak setelah mendapat obat pengendali laju nadi"],
        "obs": ["Sadar penuh", "Tenang"],
        "exam": ["Laju ventrikel terkontrol 82 x/menit, irama masih tidak teratur"],
        "diagnosis": "Atrial Fibrillation (AF)",
        "decision": "Evaluasi faktor pencetus (kafein, stres, elektrolit) & pemantauan rawat jalan",
        "rhythm": "Sangat tidak teratur tanpa pola (Irregularly irregular)",
        "p_wave": "Tidak dapat diidentifikasi (garis dasar keriting / fibrilasi)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Fokus Atrium (AF / Atrial Flutter / PAC)",
        "terms": ["atrial fibrilasi", "af", "rate control", "82", "terkontrol"],
    },
    # --- Patient 006 (Bu Ratna) ---
    {
        "case_id": "case016", "patient_id": "patient006", "visit_num": 1, "difficulty": "Hard",
        "title": "Berdebar Mendadak 180 x/menit", "est_time": 7,
        "record": "209", "symbol": "A", "occ": 4,
        "bp": "108/70 mmHg", "hr": 176, "rr": 24, "temp": 36.6, "spo2": 96,
        "complaints": ["Jantung berdebar muncul tiba-tiba seperti Genderang", "Dada terasa penuh"],
        "obs": ["Sadar penuh", "Tampak cemas"],
        "exam": ["Takikardia reguler sangat cepat 176 x/menit"],
        "diagnosis": "Supraventricular Tachycardia (SVT)",
        "decision": "Tatalaksana emergensi / protokol ACLS & kardioversi/defibrilasi segera",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Tidak dapat diidentifikasi (garis dasar keriting / fibrilasi)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Fokus Supraventrikel (SVT / SVES)",
        "terms": ["svt", "supraventrikel", "176", "qrs sempit", "teratur", "mendadak"],
    },
    {
        "case_id": "case017", "patient_id": "patient006", "visit_num": 2, "difficulty": "Easy",
        "title": "Pasca Konversi Irama Normal", "est_time": 4,
        "record": "115", "symbol": "N", "occ": 2,
        "bp": "118/76 mmHg", "hr": 75, "rr": 18, "temp": 36.6, "spo2": 99,
        "complaints": ["Debaran cepat sudah berhenti total setelah penanganan"],
        "obs": ["Sadar penuh", "Tenang"],
        "exam": ["Nadi reguler 75 x/menit"],
        "diagnosis": "Normal Sinus Rhythm (NSR)",
        "decision": "Observasi & edukasi gaya hidup (tanpa terapi farmakologis segera)",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Irama Sinus Normal (Normal Sinus Rhythm)",
        "terms": ["normal", "sinus", "teratur", "75"],
    },
    {
        "case_id": "case018", "patient_id": "patient006", "visit_num": 3, "difficulty": "Medium",
        "title": "Ekstrasistol Atrial saat Kontrol", "est_time": 6,
        "record": "222", "symbol": "A", "occ": 3,
        "bp": "124/80 mmHg", "hr": 84, "rr": 18, "temp": 36.6, "spo2": 98,
        "complaints": ["Sesekali terasa detak awal ringan saat lembur"],
        "obs": ["Sadar penuh", "Kooperatif"],
        "exam": ["Nadi sesekali muncul lebih awal"],
        "diagnosis": "Premature Atrial Contraction (PAC / AES)",
        "decision": "Rujuk ke Dokter Spesialis Jantung (Sp.JP) untuk evaluasi Holter monitoring",
        "rhythm": "Tidak teratur — terdapat denyut prematur (Irregular with premature beats)",
        "p_wave": "Bentuk berbeda/runcing pada denyut prematur (fokus atrium)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Ada — Atrial Ekstrasistol (AES/PAC) dengan QRS sempit",
        "overall": "Aritmia Fokus Atrium (AF / Atrial Flutter / PAC)",
        "terms": ["pac", "aes", "atrial", "qrs sempit", "prematur"],
    },
    # --- Patient 007 (Pak Slamet) ---
    {
        "case_id": "case019", "patient_id": "patient007", "visit_num": 1, "difficulty": "Easy",
        "title": "Denyut Nadi Lambat & Pusing", "est_time": 5,
        "record": "116", "symbol": "N", "occ": 2,
        "bp": "104/66 mmHg", "hr": 48, "rr": 18, "temp": 36.5, "spo2": 97,
        "complaints": ["Kepala terasa melayang saat bangun dari duduk", "Mudah lelah"],
        "obs": ["Sadar penuh", "Tampak agak lemas"],
        "exam": ["Bradikardia teratur 48 x/menit"],
        "diagnosis": "Sinus Bradycardia",
        "decision": "Rujuk ke Dokter Spesialis Jantung (Sp.JP) untuk evaluasi Holter monitoring",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Nodus SA (Sinus Takikardia / Bradikardia / Sinus Aritmia)",
        "terms": ["sinus bradikardia", "hr < 60", "48", "teratur", "pusing"],
    },
    {
        "case_id": "case020", "patient_id": "patient007", "visit_num": 2, "difficulty": "Hard",
        "title": "Irama Pengganti dari Nodus AV", "est_time": 7,
        "record": "220", "symbol": "N", "occ": 3,
        "bp": "100/64 mmHg", "hr": 50, "rr": 19, "temp": 36.5, "spo2": 96,
        "complaints": ["Lemas menetap dan pusing berulang"],
        "obs": ["Sadar penuh", "Gerak lambat"],
        "exam": ["Nadi lambat teratur 50 x/menit"],
        "diagnosis": "Junctional Rhythm / Ekstrasistol (JES)",
        "decision": "Rujuk ke Dokter Spesialis Jantung (Sp.JP) untuk evaluasi Holter monitoring",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Terbalik (retrograde) di depan atau di belakang kompleks QRS",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Fokus AV Junctional (Junctional Rhythm / JES)",
        "terms": ["junctional", "nodus av", "p terbalik", "40-60", "50"],
    },
    {
        "case_id": "case021", "patient_id": "patient007", "visit_num": 3, "difficulty": "Easy",
        "title": "Evaluasi Pemulihan Nodus SA", "est_time": 4,
        "record": "117", "symbol": "N", "occ": 2,
        "bp": "120/76 mmHg", "hr": 66, "rr": 17, "temp": 36.6, "spo2": 98,
        "complaints": ["Pusing sudah hilang, aktivitas harian kembali lancar"],
        "obs": ["Sadar penuh", "Bugar"],
        "exam": ["Nadi reguler 66 x/menit"],
        "diagnosis": "Normal Sinus Rhythm (NSR)",
        "decision": "Observasi & edukasi gaya hidup (tanpa terapi farmakologis segera)",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Irama Sinus Normal (Normal Sinus Rhythm)",
        "terms": ["normal", "sinus", "teratur", "66"],
    },
    # --- Patient 008 (Mas Dimas) ---
    {
        "case_id": "case022", "patient_id": "patient008", "visit_num": 1, "difficulty": "Easy",
        "title": "Pemeriksaan Kesehatan Berkala", "est_time": 4,
        "record": "121", "symbol": "N", "occ": 2,
        "bp": "118/76 mmHg", "hr": 72, "rr": 17, "temp": 36.6, "spo2": 99,
        "complaints": ["Medical check-up rutin kantor", "Tidak ada keluhan saat ini"],
        "obs": ["Sadar penuh", "Kooperatif"],
        "exam": ["Dalam batas normal"],
        "diagnosis": "Normal Sinus Rhythm (NSR)",
        "decision": "Observasi & edukasi gaya hidup (tanpa terapi farmakologis segera)",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Irama Sinus Normal (Normal Sinus Rhythm)",
        "terms": ["normal", "sinus", "teratur", "72"],
    },
    {
        "case_id": "case023", "patient_id": "patient008", "visit_num": 2, "difficulty": "Medium",
        "title": "Berdebar Setelah Lembur & Merokok", "est_time": 6,
        "record": "221", "symbol": "V", "occ": 4,
        "bp": "132/84 mmHg", "hr": 90, "rr": 19, "temp": 36.6, "spo2": 98,
        "complaints": ["Jantung terasa berdegup kencang sesekali setelah begadang"],
        "obs": ["Sadar penuh", "Tampak kurang tidur"],
        "exam": ["Nadi sesekali melompat"],
        "diagnosis": "Premature Ventricular Contraction (PVC / VES)",
        "decision": "Evaluasi faktor pencetus (kafein, stres, elektrolit) & pemantauan rawat jalan",
        "rhythm": "Tidak teratur — terdapat denyut prematur (Irregular with premature beats)",
        "p_wave": "Tidak tampak sebelum denyut prematur tertentu",
        "qrs": "Melebar (> 0,12 detik / > 3 kotak kecil) hanya pada denyut prematur",
        "premature": "Ada — Ventrikel Ekstrasistol (VES/PVC) tunggal / sporadis",
        "overall": "Aritmia Fokus Ventrikel (VES/PVC / Ventrikel Takikardi)",
        "terms": ["pvc", "ves", "sporadis", "qrs melebar", "stres", "rokok"],
    },
    {
        "case_id": "case024", "patient_id": "patient008", "visit_num": 3, "difficulty": "Hard",
        "title": "Pola Trigemini Saat Stres Akut", "est_time": 7,
        "record": "223", "symbol": "V", "occ": 6,
        "bp": "138/88 mmHg", "hr": 96, "rr": 20, "temp": 36.7, "spo2": 97,
        "complaints": ["Berdebar berirama teratur setiap beberapa detik"],
        "obs": ["Sadar penuh", "Cemas"],
        "exam": ["Terdapat denyut prematur setiap 2 denyut normal (trigemini)"],
        "diagnosis": "Premature Ventricular Contraction (PVC / VES)",
        "decision": "Rujuk ke Dokter Spesialis Jantung (Sp.JP) untuk evaluasi Holter monitoring",
        "rhythm": "Tidak teratur — terdapat denyut prematur (Irregular with premature beats)",
        "p_wave": "Tidak tampak sebelum denyut prematur tertentu",
        "qrs": "Melebar (> 0,12 detik / > 3 kotak kecil) hanya pada denyut prematur",
        "premature": "Ada — Ventrikel Ekstrasistol berpola (Bigemini / Trigemini / Couplet)",
        "overall": "Aritmia Fokus Ventrikel (VES/PVC / Ventrikel Takikardi)",
        "terms": ["pvc", "ves", "trigemini", "berpola", "qrs melebar"],
    },
    # --- Patient 009 (Bu Endang) ---
    {
        "case_id": "case025", "patient_id": "patient009", "visit_num": 1, "difficulty": "Medium",
        "title": "Gelombang Gigi Gergaji", "est_time": 6,
        "record": "202", "symbol": "N", "occ": 4,
        "bp": "142/88 mmHg", "hr": 104, "rr": 21, "temp": 36.6, "spo2": 96,
        "complaints": ["Jantung berdebar stabil namun terasa cepat", "Mudah lelah"],
        "obs": ["Sadar penuh", "Kooperatif"],
        "exam": ["Nadi teratur 104 x/menit"],
        "diagnosis": "Atrial Flutter",
        "decision": "Rujuk ke Dokter Spesialis Jantung (Sp.JP) untuk evaluasi Holter monitoring",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Berbentuk gigi gergaji teratur (saw-tooth)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Fokus Atrium (AF / Atrial Flutter / PAC)",
        "terms": ["atrial flutter", "gigi gergaji", "saw-tooth", "atrium", "qrs sempit"],
    },
    {
        "case_id": "case026", "patient_id": "patient009", "visit_num": 2, "difficulty": "Hard",
        "title": "Perubahan ke Fibrilasi Atrium", "est_time": 7,
        "record": "219", "symbol": "N", "occ": 4,
        "bp": "146/90 mmHg", "hr": 118, "rr": 22, "temp": 36.6, "spo2": 95,
        "complaints": ["Debaran berubah menjadi sangat acak dan tidak beraturan"],
        "obs": ["Sadar penuh", "Sedikit sesak"],
        "exam": ["Irama jantung sangat tidak teratur"],
        "diagnosis": "Atrial Fibrillation (AF)",
        "decision": "Pemberian terapi antiaritmia / beta-blocker & pemeriksaan ekokardiografi",
        "rhythm": "Sangat tidak teratur tanpa pola (Irregularly irregular)",
        "p_wave": "Tidak dapat diidentifikasi (garis dasar keriting / fibrilasi)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Fokus Atrium (AF / Atrial Flutter / PAC)",
        "terms": ["atrial fibrilasi", "af", "irregularly irregular", "keriting"],
    },
    {
        "case_id": "case027", "patient_id": "patient009", "visit_num": 3, "difficulty": "Easy",
        "title": "Takikardia Sinus Saat Cemas", "est_time": 5,
        "record": "122", "symbol": "N", "occ": 2,
        "bp": "136/84 mmHg", "hr": 110, "rr": 21, "temp": 36.6, "spo2": 98,
        "complaints": ["Jantung berdebar menjelang pemeriksaan darah"],
        "obs": ["Sadar penuh", "Tampak tegang"],
        "exam": ["Takikardia reguler 110 x/menit"],
        "diagnosis": "Sinus Tachycardia",
        "decision": "Evaluasi faktor pencetus (kafein, stres, elektrolit) & pemantauan rawat jalan",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Nodus SA (Sinus Takikardia / Bradikardia / Sinus Aritmia)",
        "terms": ["sinus takikardia", "110", "teratur", "cemas", "qrs sempit"],
    },
    # --- Patient 010 (Pak Darmawan) ---
    {
        "case_id": "case028", "patient_id": "patient010", "visit_num": 1, "difficulty": "Easy",
        "title": "Efek Dosis Beta-Blocker Berlebih", "est_time": 5,
        "record": "123", "symbol": "N", "occ": 2,
        "bp": "106/68 mmHg", "hr": 52, "rr": 17, "temp": 36.5, "spo2": 98,
        "complaints": ["Badan terasa lesu dan nadi lambat sejak peningkatan dosis obat"],
        "obs": ["Sadar penuh", "Tenang"],
        "exam": ["Bradikardia teratur 52 x/menit"],
        "diagnosis": "Sinus Bradycardia",
        "decision": "Evaluasi faktor pencetus (kafein, stres, elektrolit) & pemantauan rawat jalan",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Normal (positif di Lead II, selalu diikuti QRS)",
        "qrs": "Sempit / Normal (0,06 – 0,12 detik / ≤ 3 kotak kecil)",
        "premature": "Tidak ada denyut prematur",
        "overall": "Aritmia Nodus SA (Sinus Takikardia / Bradikardia / Sinus Aritmia)",
        "terms": ["sinus bradikardia", "52", "beta-blocker", "teratur"],
    },
    {
        "case_id": "case029", "patient_id": "patient010", "visit_num": 2, "difficulty": "Hard",
        "title": "Ekstrasistol Ventrikel Multifokal", "est_time": 7,
        "record": "233", "symbol": "V", "occ": 6,
        "bp": "154/94 mmHg", "hr": 102, "rr": 22, "temp": 36.6, "spo2": 95,
        "complaints": ["Berdebar keras tidak beraturan disertai rasa tidak nyaman di dada"],
        "obs": ["Sadar penuh", "Tampak lelah"],
        "exam": ["Nadi ireguler dengan denyut prematur sering"],
        "diagnosis": "Premature Ventricular Contraction (PVC / VES)",
        "decision": "Pemberian terapi antiaritmia / beta-blocker & pemeriksaan ekokardiografi",
        "rhythm": "Tidak teratur — terdapat denyut prematur (Irregular with premature beats)",
        "p_wave": "Tidak tampak sebelum denyut prematur tertentu",
        "qrs": "Melebar (> 0,12 detik / > 3 kotak kecil) hanya pada denyut prematur",
        "premature": "Ada — Ventrikel Ekstrasistol berpola (Bigemini / Trigemini / Couplet)",
        "overall": "Aritmia Fokus Ventrikel (VES/PVC / Ventrikel Takikardi)",
        "terms": ["pvc", "ves", "multifokal", "qrs melebar", "ventrikel"],
    },
    {
        "case_id": "case030", "patient_id": "patient010", "visit_num": 3, "difficulty": "Hard",
        "title": "Takikardia Ventrikel Mengancam Jiwa", "est_time": 8,
        "record": "215", "symbol": "V", "occ": 6,
        "bp": "88/54 mmHg", "hr": 172, "rr": 30, "temp": 36.4, "spo2": 90,
        "complaints": ["Berdebar sangat hebat", "Nyeri dada", "Pandangan gelap hampir pingsan"],
        "obs": ["Pucat", "Diaforesis (keringat dingin)", "Hipotensi"],
        "exam": ["Takikardia kompleks lebar 172 x/menit", "Perfusi perifer menurun"],
        "diagnosis": "Ventricular Tachycardia (VT)",
        "decision": "Tatalaksana emergensi / protokol ACLS & kardioversi/defibrilasi segera",
        "rhythm": "Teratur (Regular)",
        "p_wave": "Tidak tampak sebelum denyut prematur tertentu",
        "qrs": "Melebar (> 0,12 detik / > 3 kotak kecil) pada seluruh kompleks QRS",
        "premature": "Ada — Ventrikel Ekstrasistol berpola (Bigemini / Trigemini / Couplet)",
        "overall": "Aritmia Fokus Ventrikel (VES/PVC / Ventrikel Takikardi)",
        "terms": ["ventrikel takikardi", "vt", "172", "qrs lebar", "hipotensi", "acls", "kardioversi"],
    },
]


def extract_mitbih_segments(
    record: str,
    target_symbol: str,
    occurrence_index: int = 0,
    viewer_seconds: float = 10.0,
) -> tuple[np.ndarray, np.ndarray, int]:
    """Ekstrak 360 sampel (ecg.npy) & 10 detik (ecg_full.npy) dari MIT-BIH."""
    record_path = DATASET_DIR / record
    signal, _ = wfdb.rdsamp(str(record_path))
    annotation = wfdb.rdann(str(record_path), "atr")

    lead_signal = signal[:, 0].astype(np.float32)
    half_viewer = int((viewer_seconds * SAMPLING_RATE) // 2)
    half_beat = 180

    valid_samples = [
        int(s)
        for s, sym in zip(annotation.sample, annotation.symbol)
        if sym == target_symbol and half_viewer <= s < (len(lead_signal) - half_viewer)
    ]

    # Fallback jika simbol spesifik ('A' atau 'V') kurang dari batas margin
    if not valid_samples:
        valid_samples = [
            int(s)
            for s in annotation.sample
            if half_viewer <= s < (len(lead_signal) - half_viewer)
        ]

    chosen_sample = valid_samples[min(occurrence_index, len(valid_samples) - 1)]
    ecg_full = lead_signal[chosen_sample - half_viewer : chosen_sample + half_viewer]
    ecg_beat = lead_signal[chosen_sample - half_beat : chosen_sample + half_beat]

    return ecg_beat, ecg_full, chosen_sample


def build_case_json(spec: dict, annotation_index: int) -> dict:
    """Bangun struktur case.json tervalidasi untuk 1 kunjungan."""
    return {
        "id": spec["case_id"],
        "version": "1.3",
        "story": {
            "hospital": "RS Harapan Sehat",
            "department": "Poli Jantung",
            "time": f"Kunjungan #{spec['visit_num']}",
        },
        "dialogue": {
            "nurse_intro": f"Dok, pasien berikutnya datang dengan keluhan: {spec['complaints'][0].lower()}.",
            "doctor_intro": "Selamat pagi, saya dokter muda yang akan memeriksa Anda hari ini. Apa yang Anda rasakan?",
            "patient_opening": f"Pagi Dok... {spec['complaints'][0].lower()}.",
            "patient_responses": spec["complaints"][1:] or ["Keluhan ini muncul sebelum saya datang ke poli."],
        },
        "clinical": {
            "chief_complaint": spec["complaints"],
            "general_observation": spec["obs"],
            "vital_signs": {
                "blood_pressure": spec["bp"],
                "heart_rate": spec["hr"],
                "respiratory_rate": spec["rr"],
                "temperature": spec["temp"],
                "spo2": spec["spo2"],
            },
            "physical_exam": spec["exam"],
        },
        "investigations": {
            "available": ["Medical History", "Vital Sign", "ECG"],
        },
        "ecg": {
            "dataset": "MIT-BIH",
            "record": spec["record"],
            "lead": "MLII (Lead II)",
            "sampling_rate": SAMPLING_RATE,
            "file": "ecg.npy",
            "viewer_file": "ecg_full.npy",
            "annotation_index": annotation_index,
        },
        "assessment": {
            "reference": {
                "diagnosis": spec["diagnosis"],
                "clinical_decision": spec["decision"],
            },
            "domains": ["D1", "D2", "D3", "D4", "D5", "D6"],
            "rubric_version": "validated-1.0",
            "weights": None,
            "rubric": {
                "clinical_information": {
                    "expected_information": [
                        "Keluhan utama",
                        "Riwayat kejadian",
                        "Kondisi umum",
                        "Vital signs",
                    ],
                    "expected_investigations": ["Medical History", "Vital Sign", "ECG"],
                    "relevant_findings": spec["complaints"] + [f"Tekanan darah {spec['bp']}", f"Heart rate {spec['hr']}"],
                    "distractors": DISTRACTORS_D1,
                },
                "ecg_interpretation": {
                    "fields": {
                        "rhythm": {"expected": spec["rhythm"], "label": "Irama"},
                        "p_wave": {"expected": spec["p_wave"], "label": "Gelombang P"},
                        "qrs": {"expected": spec["qrs"], "label": "Kompleks QRS"},
                        "premature_beat": {"expected": spec["premature"], "label": "Denyut Prematur"},
                        "overall_interpretation": {"expected": spec["overall"], "label": "Kesimpulan Irama"},
                    }
                },
                "diagnostic_reasoning": {
                    "evidence_terms": spec["terms"],
                    "link_terms": ["karena", "sehingga", "sesuai", "mendukung", "menunjukkan"],
                },
                "decision_reasoning": {
                    "evidence_terms": spec["terms"] + ["hemodinamik", "tatalaksana", "evaluasi"],
                    "link_terms": ["karena", "sehingga", "sesuai", "mendukung", "mencegah"],
                },
            },
            "rubric_descriptors_ref": "services/rubric.py",
            "scoring_policy": {
                "scale": [0, 1, 2, 3, 4],
                "status": "validated",
                "expert_validation_required": False,
                "weights_applied": True,
                "pass_fail_applied": False,
            },
        },
        "feedback": {
            "success": f"Tepat! Diagnosis {spec['diagnosis']} dan rencana klinis Anda sudah sesuai dengan bukti klinis dan rekaman EKG.",
            "failure": f"Tinjau kembali karakteristik gelombang EKG dan tanda vital pasien yang mengarah pada {spec['diagnosis']}.",
        },
    }


def main() -> None:
    PATIENTS_DIR.mkdir(parents=True, exist_ok=True)
    CASES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Generate seluruh 29 kasus baru (case002 - case030)
    specs_by_patient: dict[str, list[dict]] = {}
    for spec in CASE_SPECS:
        specs_by_patient.setdefault(spec["patient_id"], []).append(spec)

        ecg_beat, ecg_full, ann_idx = extract_mitbih_segments(
            record=spec["record"],
            target_symbol=spec["symbol"],
            occurrence_index=spec["occ"],
        )

        case_dir = CASES_DIR / spec["case_id"]
        case_dir.mkdir(parents=True, exist_ok=True)

        np.save(case_dir / "ecg.npy", ecg_beat)
        np.save(case_dir / "ecg_full.npy", ecg_full)

        case_json = build_case_json(spec, ann_idx)
        (case_dir / "case.json").write_text(
            json.dumps(case_json, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"✅ {spec['case_id']} ({spec['diagnosis']}) -> Record {spec['record']} sample {ann_idx}")

    # 2. Generate file profil pasien 2 - 10 (data/patients/patient002.json - patient010.json)
    for p_info in NEW_PATIENTS:
        pid = p_info["id"]
        p_specs = sorted(specs_by_patient[pid], key=lambda x: x["visit_num"])

        visits = []
        for idx, sp in enumerate(p_specs):
            visits.append(
                {
                    "id": f"visit00{sp['visit_num']}",
                    "visit_number": sp["visit_num"],
                    "difficulty": sp["difficulty"],
                    "title": sp["title"],
                    "history": p_info["history"],
                    "learning_goals": [
                        f"Mengidentifikasi {sp['diagnosis']}",
                        "Interpretasi grid EKG standar 25 mm/s",
                        "Pengambilan keputusan klinis",
                    ],
                    "estimated_time": sp["est_time"],
                    "case_id": sp["case_id"],
                    "ecg_file": "",
                    "unlocked": idx == 0,
                    "completed": False,
                    "score": 0,
                }
            )

        patient_payload = {
            **p_info,
            "current_visit": 0,
            "unlocked": True,
            "visits": visits,
        }

        (PATIENTS_DIR / f"{pid}.json").write_text(
            json.dumps(patient_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"👤 {pid}.json ({p_info['name']}) selesai dibuat dengan 3 kunjungan.")


if __name__ == "__main__":
    main()