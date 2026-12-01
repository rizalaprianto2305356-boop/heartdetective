# Step 10 — Integrasi Bobot AHP

AssessmentEngine sekarang membaca `assessment.weights` dari `case.json` secara opsional.

- Jika `weights` belum ada/null: sistem memakai nilai draft tidak berbobot.
- Jika keenam bobot D1–D6 tersedia dan positif: bobot dinormalisasi dan digunakan untuk menghitung nilai berbobot.
- Bobot tidak di-hard-code.
- Status lulus/gagal tetap belum diterapkan.

Format konfigurasi setelah hasil AHP tervalidasi:

```json
"weights": {
  "D1": 0.00,
  "D2": 0.00,
  "D3": 0.00,
  "D4": 0.00,
  "D5": 0.00,
  "D6": 0.00
}
```

Angka di atas hanya format, bukan bobot penelitian.
