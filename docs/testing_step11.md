# Step 11 — Testing

## Tujuan
Memastikan kontrak data, assessment engine, AHP, repository, dan session state aman sebelum integrasi/demo.

## Automated tests
Suite berada di `tests/` dan dijalankan melalui `pytest.ini` agar skrip uji legacy yang membutuhkan dependency eksternal tidak ikut collection.

Coverage prototype:
- CASE001 dapat dimuat dengan schema v1.2.
- Repository patient/case dapat memuat data utama.
- Assessment D1–D6 menghasilkan 6 domain.
- Jawaban lengkap menghasilkan 100/100 pada rubric draft.
- Jawaban kosong tidak menerima kredit.
- Bobot AHP valid dinormalisasi dan diterapkan.
- Bobot AHP tidak lengkap ditolak dan engine fallback ke nilai draft.
- Enam domain menghasilkan 15 pairwise comparisons.
- Matrix AHP dengan judgment lengkap dan sama menghasilkan bobot 1/6 dan CR 0.
- Judgment AHP yang hilang/non-positif ditolak.
- Agregasi expert menggunakan geometric mean.
- Pergantian case membersihkan state gameplay dan state internal ECG case sebelumnya.

## Hasil
`13 passed`.

Static compilation terhadap package utama (`app.py`, `views`, `models`, `services`, `core`, `components`, `styles`, `tools`) juga berhasil.

## Catatan dependency
Environment pengujian ini tidak memiliki Streamlit, TensorFlow, dan wfdb. Karena itu pengujian penuh runtime Streamlit dan inference CNN-LSTM belum dilakukan di environment ini. Hal tersebut bukan dianggap lulus; perlu smoke test di environment aplikasi yang memasang `requirements.txt`.

## Perbaikan yang ditemukan
1. State internal ECG dan evidence case-scoped dibersihkan ketika berpindah case.
2. `feedback.py` menyimpan `final_percentage`, bukan selalu `draft_percentage`.
3. `Visit.from_dict()` sekarang mempertahankan `ecg_file`.
4. `decision.py` menghapus `st.rerun()` redundant setelah `go_to()`.
5. AHP matrix sekarang menolak pairwise judgment yang belum lengkap.
6. Agregasi AHP menolak judgment non-positif.

## Status metodologi
Testing ini memvalidasi implementasi teknis prototype. Hasil ini tidak menggantikan expert validation rubric maupun validasi bobot AHP.
