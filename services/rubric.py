"""Shared draft rubric metadata for Heart Detective D1-D6.

The descriptors define observable performance levels for the prototype.
They are not expert-validated and must not be treated as final research weights.
"""
from __future__ import annotations

DRAFT_RUBRIC_VERSION = "draft-2"

RUBRIC_DESCRIPTORS = {
    "D1": {
        "name": "Clinical Information",
        "focus": "Pemilihan informasi klinis yang relevan terhadap masalah pasien.",
        "levels": {
            0: "Tidak memilih informasi relevan atau tidak memberikan jawaban.",
            1: "Memilih sebagian kecil informasi relevan dengan banyak informasi yang tidak mendukung.",
            2: "Memilih sebagian informasi relevan, tetapi masih melewatkan temuan penting.",
            3: "Memilih sebagian besar informasi relevan dan hanya melewatkan sedikit temuan penting.",
            4: "Memilih informasi klinis utama yang relevan secara lengkap dan tepat.",
        },
    },
    "D2": {
        "name": "ECG Interpretation",
        "focus": "Identifikasi karakteristik ECG yang menjadi dasar interpretasi.",
        "levels": {
            0: "Tidak memberikan interpretasi ECG.",
            1: "Hanya satu karakteristik ECG yang diidentifikasi dengan tepat.",
            2: "Beberapa karakteristik ECG diidentifikasi dengan tepat, tetapi masih terdapat kesalahan penting.",
            3: "Sebagian besar karakteristik ECG diidentifikasi dengan tepat.",
            4: "Seluruh karakteristik ECG yang dinilai diidentifikasi dengan tepat.",
        },
    },
    "D3": {
        "name": "Diagnosis",
        "focus": "Ketepatan diagnosis berdasarkan keseluruhan informasi kasus.",
        "levels": {
            0: "Diagnosis tidak sesuai dengan diagnosis referensi kasus.",
            1: "Diagnosis menunjukkan arah masalah yang sangat umum tetapi tidak spesifik.",
            2: "Diagnosis sebagian berhubungan dengan kasus tetapi belum tepat.",
            3: "Diagnosis mendekati diagnosis referensi dan menunjukkan pemahaman masalah utama.",
            4: "Diagnosis sesuai dengan diagnosis referensi kasus.",
        },
    },
    "D4": {
        "name": "Diagnostic Reasoning",
        "focus": "Hubungan antara bukti klinis/ECG dan diagnosis yang dipilih.",
        "levels": {
            0: "Tidak memberikan alasan diagnosis.",
            1: "Alasan sangat umum dan tidak menghubungkan bukti dengan diagnosis.",
            2: "Menyebutkan setidaknya satu bukti relevan tetapi hubungan dengan diagnosis masih lemah.",
            3: "Menghubungkan bukti klinis atau ECG dengan diagnosis secara cukup jelas.",
            4: "Mengintegrasikan beberapa bukti utama dan menjelaskan hubungan logisnya dengan diagnosis.",
        },
    },
    "D5": {
        "name": "Clinical Decision",
        "focus": "Ketepatan keputusan klinis pada konteks kasus simulasi.",
        "levels": {
            0: "Keputusan tidak sesuai dengan keputusan referensi kasus.",
            1: "Keputusan tidak menunjukkan arah penanganan yang sesuai.",
            2: "Keputusan memiliki sebagian kesesuaian dengan kebutuhan kasus tetapi belum tepat.",
            3: "Keputusan cukup sesuai dengan kebutuhan kasus namun belum menjadi pilihan referensi.",
            4: "Keputusan sesuai dengan keputusan referensi kasus.",
        },
    },
    "D6": {
        "name": "Decision Reasoning",
        "focus": "Justifikasi keputusan menggunakan kondisi pasien dan temuan pemeriksaan.",
        "levels": {
            0: "Tidak memberikan alasan keputusan.",
            1: "Alasan sangat umum dan tidak menggunakan bukti kasus.",
            2: "Menggunakan setidaknya satu bukti kasus tetapi hubungan dengan keputusan masih lemah.",
            3: "Menghubungkan bukti kasus dengan keputusan secara cukup jelas.",
            4: "Mengintegrasikan beberapa bukti utama dan menjelaskan mengapa keputusan tersebut sesuai.",
        },
    },
}
