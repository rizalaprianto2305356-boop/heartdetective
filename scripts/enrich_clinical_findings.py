from __future__ import annotations

import json
from pathlib import Path

CASES_DIR = Path("cases")

# ==========================================================
# DATA KLINIS TERSTRUKTUR LENGKAP (case001 - case030)
# Menyelaraskan chief_complaint, general_observation,
# physical_exam, dan relevant_findings D1 dengan dialog.
# ==========================================================

CLINICAL_UPDATES: dict[str, dict] = {
    "case001": {
        "chief_complaint": [
            "Jantung berdebar sejak selesai berkebun pagi hari",
            "Cepat lelah meski hanya berjalan jarak pendek",
            "Dada sebelah kiri terasa tidak nyaman dan mengganjal",
            "Tidak ada riwayat pingsan (sinkop)",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Kooperatif saat anamnesis",
            "Tampak sedikit cemas",
        ],
        "physical_exam": [
            "Akral hangat, perfusi perifer baik",
            "Tidak ditemukan edema pada kedua tungkai",
            "Palpasi nadi radialis: irama dasar teratur dengan sesekali denyut prematur dan jeda",
        ],
    },
    "case002": {
        "chief_complaint": [
            "Kontrol rutin satu bulan pasca terapi aritmia dan hipertensi",
            "Keluhan jantung berdebar sudah menghilang",
            "Stamina membaik saat beraktivitas ringan di pagi hari",
            "Tidak ada nyeri dada, sesak napas, maupun pusing",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Kooperatif",
            "Tampak tenang dan bugar",
        ],
        "physical_exam": [
            "Akral hangat",
            "Tidak ada edema tungkai",
            "Auskultasi jantung: bunyi S1 dan S2 reguler, tidak terdengar ekstra sistol maupun murmur",
        ],
    },
    "case003": {
        "chief_complaint": [
            "Jantung berdebar hebat beruntun sejak kemarin sore",
            "Kepala terasa melayang dan kliyengan saat berdiri",
            "Napas terasa pendek setelah aktivitas mencangkul",
            "Riwayat menghentikan obat jantung dan hipertensi sendiri sejak seminggu lalu",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak gelisah dan lemas",
        ],
        "physical_exam": [
            "Akral hangat",
            "Tidak ditemukan edema tungkai",
            "Auskultasi jantung: irama tidak teratur dengan denyut prematur berpola setiap 2 denyut (bigemini)",
        ],
    },
    "case004": {
        "chief_complaint": [
            "Jantung berdebar cepat namun teratur sejak semalam",
            "Badan demam dan terasa panas dingin sejak dua hari terakhir",
            "Tenggorokan kering dan kurang asupan cairan",
            "Badan terasa sangat lemas tanpa nyeri dada maupun pingsan",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Mukosa bibir tampak agak kering",
            "Tampak lemas",
        ],
        "physical_exam": [
            "Akral hangat, turgor kulit cukup",
            "Takikardia reguler 116 x/menit tanpa bunyi jantung tambahan",
            "Suara napas vesikuler normal pada kedua lapang paru",
        ],
    },
    "case005": {
        "chief_complaint": [
            "Sensasi detak jantung berhenti sejenak lalu menghentak keras di dada",
            "Keluhan muncul beberapa kali per jam saat duduk beristirahat",
            "Cepat lelah saat berdiri mengajar di kelas",
            "Tidak ada demam berulang, sesak malam hari, maupun bengkak kaki",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Kooperatif",
            "Tampak sedikit lelah",
        ],
        "physical_exam": [
            "Akral hangat, tidak ada edema perifer",
            "Palpasi nadi: teraba denyut prematur sporadis diikuti jeda kompensasi",
            "Tidak terdengar ronkhi pada basal paru",
        ],
    },
    "case006": {
        "chief_complaint": [
            "Kontrol rutin bulanan pasca penyesuaian obat hipertensi",
            "Sensasi detak jantung menghentak sudah tidak pernah muncul",
            "Stamina kembali stabil saat mengajar dan beraktivitas",
            "Tidak ada keluhan pusing, nyeri dada, maupun sesak napas",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak nyaman dan tenang",
        ],
        "physical_exam": [
            "Irama jantung dan nadi teratur 76 x/menit",
            "Tidak ditemukan edema pada ekstremitas bawah",
            "Bunyi jantung S1 dan S2 murni reguler",
        ],
    },
    "case007": {
        "chief_complaint": [
            "Kontrol berkala pasca pemasangan stent koroner",
            "Tidak ada keluhan nyeri dada maupun rasa tertekan",
            "Mampu berjalan santai 20 menit setiap pagi tanpa sesak",
            "Kepatuhan minum obat rutin terjaga baik",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Hemodinamik stabil",
        ],
        "physical_exam": [
            "Bunyi jantung S1 dan S2 reguler 72 x/menit",
            "Suara napas vesikuler, tidak ada ronkhi",
            "Akral hangat, tidak ada edema tungkai",
        ],
    },
    "case008": {
        "chief_complaint": [
            "Jantung berdebar tidak beraturan saat berjalan cepat atau naik tangga",
            "Dada terasa agak berat dan kurang nyaman sejak dua hari lalu",
            "Keluhan mereda setelah duduk beristirahat 5–10 menit",
            "Tidak ada keringat dingin hebat, mual, maupun pandangan gelap",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak sedikit berkeringat namun kooperatif",
        ],
        "physical_exam": [
            "Nadi radialis teraba ireguler dengan denyut ektopik yang sering muncul",
            "Tidak ada peningkatan tekanan vena jugularis (JVP normal)",
            "Akral hangat, tidak ditemukan edema tungkai",
        ],
    },
    "case009": {
        "chief_complaint": [
            "Jantung berpacu sangat kencang mendadak sejak 20 menit lalu",
            "Kepala berkunang-kunang dan pandangan mulai gelap seperti hampir pingsan",
            "Dada bagian tengah terasa tertekan berat dan tidak membaik saat duduk",
            "Sesak napas dan keluar keringat dingin di seluruh tubuh",
        ],
        "general_observation": [
            "Tampak pucat dan gelisah",
            "Diaforesis (keringat dingin) jelas",
            "Tanda ketidakstabilan hemodinamik (hipotensi)",
        ],
        "physical_exam": [
            "Akral teraba dingin dan lembap",
            "Nadi cepat dan lemah dengan frekuensi 164 x/menit",
            "Pengisian kapiler (CRT) melambat > 2 detik",
        ],
    },
    "case010": {
        "chief_complaint": [
            "Denyut nadi terasa sedikit cepat saat menarik napas dan melambat saat membuang napas",
            "Tidak ada keluhan jantung berdebar keras maupun nyeri dada",
            "Toleransi aktivitas fisik dan olahraga kampus tetap baik",
            "Tidak ada riwayat pingsan maupun pusing mendadak",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak sehat dan bugar",
        ],
        "physical_exam": [
            "Frekuensi nadi bervariasi secara siklik mengikuti fase inspirasi dan ekspirasi",
            "Bunyi jantung S1 dan S2 normal tanpa murmur",
            "Status generalis dalam batas normal",
        ],
    },
    "case011": {
        "chief_complaint": [
            "Jantung berdetak lebih awal sesekali seperti sensasi kaget di dada sejak semalam",
            "Riwayat begadang hingga dini hari dan konsumsi 3 gelas kopi hitam",
            "Keluhan muncul sporadis dan tidak berlangsung terus-menerus",
            "Tidak ada nyeri dada, sesak napas, maupun kepala pusing",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Kooperatif namun tampak sedikit cemas",
        ],
        "physical_exam": [
            "Palpasi nadi: teraba sesekali denyut prematur ringan yang kembali reguler",
            "Akral hangat, perfusi perifer baik",
            "Tidak ada kelainan pada pemeriksaan fisik jantung dan paru",
        ],
    },
    "case012": {
        "chief_complaint": [
            "Kontrol evaluasi setelah menghentikan konsumsi kopi dan memperbaiki jam tidur",
            "Sensasi detak loncat di dada sudah menghilang sepenuhnya",
            "Stamina tubuh membaik saat menjalani aktivitas kuliah",
            "Tidak ada keluhan pusing, panik, maupun cepat lelah",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak bugar dan tenang",
        ],
        "physical_exam": [
            "Nadi radialis teratur 70 x/menit dengan isi cukup",
            "Bunyi jantung S1 dan S2 reguler",
            "Pemeriksaan fisik umum dalam batas normal",
        ],
    },
    "case013": {
        "chief_complaint": [
            "Jantung berdebar sangat acak tanpa pola sejak tiga hari lalu",
            "Napas terasa pendek dan badan cepat lemas saat mengangkat barang",
            "Riwayat penyakit katup mitral jantung dan hipertensi",
            "Tidak ada nyeri dada hebat, pingsan, maupun bengkak kaki",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Kooperatif",
        ],
        "physical_exam": [
            "Terdapat defisit nadi antara apeks jantung dan arteri radialis",
            "Irama jantung ireguler total (irregularly irregular)",
            "Tidak ditemukan edema pretibial maupun ronkhi basah",
        ],
    },
    "case014": {
        "chief_complaint": [
            "Debaran jantung terasa sangat kencang dan berantakan sejak pagi",
            "Sesak napas saat berjalan jarak pendek dari tempat parkir",
            "Kepala terasa berat dan badan lemas",
            "Riwayat kurang tidur dan lupa minum obat sore kemarin",
        ],
        "general_observation": [
            "Tampak lelah dan napas agak memburu",
            "Sadar penuh (compos mentis)",
        ],
        "physical_exam": [
            "Auskultasi jantung: irama sangat tidak teratur dengan laju cepat 138 x/menit",
            "Defisit nadi jelas pada palpasi radialis",
            "Ronkhi minimal di basal paru",
        ],
    },
    "case015": {
        "chief_complaint": [
            "Kontrol evaluasi setelah mendapat obat pengendali laju denyut jantung",
            "Sesak napas berkurang banyak dan aktivitas ringan kembali lancar",
            "Debaran dada jauh lebih tenang meskipun sesekali terasa sedikit tidak rata",
            "Tidak ada keluhan pusing maupun tanda perdarahan akibat obat",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak tenang dan nyaman",
        ],
        "physical_exam": [
            "Laju ventrikel terkontrol di angka 82 x/menit",
            "Irama dasar masih ireguler namun hemodinamik stabil",
            "Tidak ada edema tungkai maupun tanda perdarahan mukosa",
        ],
    },
    "case016": {
        "chief_complaint": [
            "Jantung berpacu sangat kencang muncul mendadak (sudden onset) saat rapat 30 menit lalu",
            "Dada terasa penuh dan pembuluh darah leher terasa ikut berdenyut cepat",
            "Kepala terasa melayang dan tangan gemetar cemas tanpa pingsan",
            "Riwayat episode berdebar serupa yang dulu berhenti spontan",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak cemas dan gelisah",
        ],
        "physical_exam": [
            "Takikardia reguler sangat cepat dengan frekuensi 176 x/menit",
            "Tampak pulsasi vena jugularis cepat di leher",
            "Akral hangat, tidak terdengar ronkhi pada paru",
        ],
    },
    "case017": {
        "chief_complaint": [
            "Kontrol pasca konversi episode takikardia supraventrikel minggu lalu",
            "Tidak ada lagi serangan jantung berdebar mendadak selama seminggu",
            "Kualitas tidur membaik dan sudah menghentikan konsumsi kafein",
            "Tidak ada keluhan pusing, sesak napas, maupun rasa penuh di leher",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak tenang dan segar",
        ],
        "physical_exam": [
            "Nadi radialis teratur 75 x/menit",
            "Bunyi jantung S1 dan S2 murni reguler",
            "Pemeriksaan fisik dalam batas normal",
        ],
    },
    "case018": {
        "chief_complaint": [
            "Sesekali terasa satu detak awal ringan seperti 'deg' singkat sejak dua hari lalu",
            "Keluhan muncul terutama saat lembur akhir bulan dan kurang istirahat",
            "Tidak ada serangan berpacu kencang terus-menerus seperti dulu",
            "Tidak disertai sesak napas, nyeri dada, maupun pusing",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Kooperatif",
        ],
        "physical_exam": [
            "Nadi sesekali teraba muncul lebih awal lalu kembali teratur",
            "Akral hangat, hemodinamik stabil",
            "Tidak ditemukan kelainan fisik paru maupun ekstremitas",
        ],
    },
    "case019": {
        "chief_complaint": [
            "Kepala terasa ringan seperti melayang saat bangun dari duduk sejak tiga hari lalu",
            "Denyut nadi terhitung lambat di kisaran 45–50 x/menit",
            "Badan terasa cepat lemas dan mudah mengantuk di siang hari",
            "Tidak ada riwayat pingsan, nyeri dada, maupun konsumsi obat penurun nadi",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak agak lemas",
        ],
        "physical_exam": [
            "Bradikardia teratur dengan frekuensi 48 x/menit",
            "Tekanan darah 104/66 mmHg, akral masih hangat",
            "Bunyi jantung S1 dan S2 lambat namun teratur",
        ],
    },
    "case020": {
        "chief_complaint": [
            "Badan terasa lemas menetap dan kepala berat saat berjalan agak jauh",
            "Pandangan sempat berkunang-kunang beberapa detik saat berdiri cepat",
            "Denyut nadi tetap lambat teratur di angka 50 x/menit",
            "Tidak ada nyeri dada menjalar maupun sesak napas saat berbaring",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Gerak tampak lambat dan berhati-hati",
        ],
        "physical_exam": [
            "Nadi teratur lambat 50 x/menit dengan tekanan darah 100/64 mmHg",
            "Tidak ditemukan edema tungkai maupun ronkhi paru",
            "Perfusi perifer masih cukup",
        ],
    },
    "case021": {
        "chief_complaint": [
            "Kontrol evaluasi pasca tatalaksana dan pemantauan irama jantung",
            "Keluhan kepala melayang dan pandangan berkunang-kunang sudah hilang",
            "Denyut nadi pagi hari kembali ke kisaran 65–70 x/menit",
            "Mampu berjalan pagi santai 30 menit tanpa rasa lemas",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak bugar dan bertenaga",
        ],
        "physical_exam": [
            "Nadi radialis teratur 66 x/menit dengan isi kuat",
            "Tekanan darah 120/76 mmHg",
            "Bunyi jantung S1 dan S2 reguler normal",
        ],
    },
    "case022": {
        "chief_complaint": [
            "Pemeriksaan kesehatan berkala (medical check-up) rutin kantor",
            "Tidak ada keluhan berdebar, nyeri dada, maupun sesak napas",
            "Toleransi aktivitas fisik dan naik tangga kantor baik",
            "Tidak ada riwayat pingsan maupun penyakit jantung dalam keluarga",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak sehat dan kooperatif",
        ],
        "physical_exam": [
            "Nadi reguler 72 x/menit, tekanan darah 118/76 mmHg",
            "Bunyi jantung S1 dan S2 murni tanpa murmur",
            "Pemeriksaan fisik generalis dalam batas normal",
        ],
    },
    "case023": {
        "chief_complaint": [
            "Jantung sering terasa 'jedug' sesekali saat duduk bekerja malam sejak seminggu lalu",
            "Riwayat sering lembur hingga dini hari dengan peningkatan konsumsi rokok dan kopi",
            "Sensasi detak menghentak muncul sporadis diikuti jeda singkat",
            "Tidak disertai nyeri dada menjalar, sesak napas, maupun pusing",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak kurang tidur",
        ],
        "physical_exam": [
            "Palpasi nadi: teraba sesekali denyut prematur sporadis",
            "Akral hangat, tidak ada edema perifer",
            "Suara napas vesikuler normal",
        ],
    },
    "case024": {
        "chief_complaint": [
            "Debaran jantung terasa berpola teratur setiap beberapa detik saat stres kerja",
            "Hampir setiap dua detak biasa langsung disusul satu detak keras",
            "Dada terasa kurang nyaman sehingga sulit berkonsentrasi",
            "Belum berhenti merokok sepenuhnya dan jam tidur masih kurang",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak cemas dan tegang",
        ],
        "physical_exam": [
            "Auskultasi jantung: terdengar denyut prematur teratur setiap 2 denyut normal (trigemini)",
            "Akral hangat, hemodinamik stabil",
            "Tidak ditemukan edema tungkai",
        ],
    },
    "case025": {
        "chief_complaint": [
            "Jantung berdebar cepat namun ketukannya terasa teratur sejak empat hari lalu",
            "Mudah lelah dan napas terasa pendek saat naik tangga atau menyapu",
            "Riwayat hipertensi lama dengan pembesaran atrium",
            "Tidak ada nyeri dada tajam, pingsan, maupun bengkak pada kaki",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Kooperatif",
        ],
        "physical_exam": [
            "Nadi teratur cepat 104 x/menit",
            "Tidak ditemukan edema pretibial maupun ronkhi basah",
            "Bunyi jantung S1 dan S2 teratur cepat",
        ],
    },
    "case026": {
        "chief_complaint": [
            "Debaran jantung berubah menjadi sangat acak dan tidak beraturan sejak kemarin pagi",
            "Dada terasa tidak nyaman dan napas terasa pendek saat berjalan di dalam rumah",
            "Badan terasa lebih lemas dan cemas akibat perubahan irama",
            "Tidak ada nyeri dada hebat maupun kelemahan anggota gerak",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak sedikit sesak dan cemas",
        ],
        "physical_exam": [
            "Irama jantung sangat tidak teratur (irregularly irregular) 118 x/menit",
            "Terdapat defisit nadi antara apeks dan pergelangan tangan",
            "Tidak ada edema ekstremitas bawah",
        ],
    },
    "case027": {
        "chief_complaint": [
            "Jantung berdebar cepat dan teratur saat menunggu giliran pengambilan darah",
            "Perasaan tegang dan cemas melihat jarum suntik",
            "Saat di rumah sebelum berangkat ke poli detak jantung tenang dan normal",
            "Tidak ada sesak napas, pusing melayang, maupun nyeri dada",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak tegang dan gugup",
        ],
        "physical_exam": [
            "Takikardia reguler 110 x/menit",
            "Telapak tangan sedikit berkeringat dingin akibat kecemasan",
            "Bunyi jantung S1 dan S2 reguler tanpa ekstra sistol",
        ],
    },
    "case028": {
        "chief_complaint": [
            "Badan terasa lesu dan kurang bertenaga sejak dosis obat penurun nadi dinaikkan 5 hari lalu",
            "Denyut nadi terukur lambat di kisaran 50–54 x/menit tiap pagi",
            "Kepala terasa agak berat sesaat ketika bangun mendadak dari kursi",
            "Tidak ada nyeri dada, sesak napas, maupun pingsan",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak tenang namun agak lesu",
        ],
        "physical_exam": [
            "Bradikardia teratur 52 x/menit, tekanan darah 106/68 mmHg",
            "Akral hangat, perfusi perifer baik",
            "Tidak ditemukan edema tungkai",
        ],
    },
    "case029": {
        "chief_complaint": [
            "Dada sering terasa berdebar keras tidak beraturan seperti hentakan berbeda yang bergantian",
            "Keluhan muncul baik saat aktivitas ringan maupun saat duduk membaca koran",
            "Dada terasa agak sesak dan rasa lelah lebih berat dari biasanya",
            "Riwayat penyempitan pembuluh darah jantung dan hipertensi",
        ],
        "general_observation": [
            "Sadar penuh (compos mentis)",
            "Tampak lelah",
        ],
        "physical_exam": [
            "Nadi ireguler dengan denyut prematur sering dan bervariasi",
            "Tekanan darah 154/94 mmHg",
            "Tidak ditemukan ronkhi basah maupun edema tungkai",
        ],
    },
    "case030": {
        "chief_complaint": [
            "Nyeri dada tumpul menekan berat disertai jantung berdebar luar biasa cepat sejak 15 menit lalu",
            "Pandangan mulai gelap seperti hampir pingsan",
            "Seluruh badan keluar keringat dingin dan napas terasa sangat berat",
            "Keluhan tidak membaik dengan istirahat dan riwayat kardiomiopati iskemik",
        ],
        "general_observation": [
            "Tampak pucat, kesakitan, dan sangat lemas",
            "Diaforesis (keringat dingin) profus",
            "Tanda syok kardiogenik / hipotensi berat",
        ],
        "physical_exam": [
            "Takikardia kompleks lebar 172 x/menit dengan tekanan darah 88/54 mmHg",
            "Akral dingin dan pucat dengan perfusi perifer menurun",
            "Nadi perifer teraba cepat dan lemah",
        ],
    },
}


def main() -> None:
    updated = 0
    for case_id, clin_patch in CLINICAL_UPDATES.items():
        case_file = CASES_DIR / case_id / "case.json"
        if not case_file.exists():
            print(f"⚠️ Lewati {case_id}: {case_file} tidak ditemukan.")
            continue

        data = json.loads(case_file.read_text(encoding="utf-8"))
        clinical = data.setdefault("clinical", {})
        clinical["chief_complaint"] = clin_patch["chief_complaint"]
        clinical["general_observation"] = clin_patch["general_observation"]
        clinical["physical_exam"] = clin_patch["physical_exam"]

        # Selaraskan juga relevant_findings di rubrik D1 agar kunci evaluasi ikut terbarui
        vitals = clinical.get("vital_signs", {})
        bp = vitals.get("blood_pressure", "")
        hr = vitals.get("heart_rate", "")

        rubric_d1 = (
            data.setdefault("assessment", {})
            .setdefault("rubric", {})
            .setdefault("clinical_information", {})
        )
        rubric_d1["relevant_findings"] = (
            clin_patch["chief_complaint"]
            + clin_patch["general_observation"]
            + ([f"Tekanan darah {bp}"] if bp else [])
            + ([f"Heart rate {hr}"] if hr != "" else [])
            + clin_patch["physical_exam"]
        )

        case_file.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        updated += 1

    print(f"✅ Berhasil memperkaya keluhan utama, observasi, pemeriksaan fisik, dan kunci D1 pada {updated} kasus (case001 - case030).")


if __name__ == "__main__":
    main()