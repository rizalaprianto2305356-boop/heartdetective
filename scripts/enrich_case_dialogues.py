from __future__ import annotations

import json
from pathlib import Path

CASES_DIR = Path("cases")

# ==========================================================
# DIALOG ANAMNESIS DIPERKAYA (case001 - case030)
# Mempertahankan 100% fakta klinis tanpa mengubah kunci D1-D6
# ==========================================================

RICH_DIALOGUES: dict[str, dict] = {
    "case001": {
        "nurse_intro": "Dok, pasien berikutnya Kakek Purno, 75 tahun, datang ke Poli Jantung pagi ini dengan keluhan jantung berdebar sejak selesai beraktivitas di kebun.",
        "doctor_intro": "Selamat pagi Kakek Purno, saya dokter muda yang akan memeriksa Kakek hari ini. Silakan duduk yang nyaman, bisa ceritakan apa yang Kakek rasakan sejak pagi tadi?",
        "patient_opening": "Pagi Dok... sejak selesai berkebun pagi tadi jantung saya terasa berdebar-debar tidak enak, rasanya seperti ada detakan yang menghentak di dada.",
        "patient_responses": [
            "Tadi pagi sekitar jam tujuh saya menyiram tanaman dan mencabut rumput sebentar di halaman belakang, lalu tiba-tiba dada mulai berdebar.",
            "Setelah itu badan saya terasa cepat sekali lelah, padahal hanya berjalan pelan dari kebun masuk ke dalam rumah.",
            "Kadang-kadang bagian dada sebelah kiri terasa kurang nyaman dan agak mengganjal, meskipun tidak sampai nyeri tajam.",
            "Alhamdulillah saya tidak sampai pingsan, mata juga tidak gelap, hanya saja kalau berdiri lama terasa agak capek.",
            "Saya memang punya riwayat tekanan darah tinggi sejak beberapa tahun lalu dan rutin kontrol, namun baru kali ini merasakan debaran seperti ini.",
            "Terus terang saya jadi agak khawatir Dok, takutnya jantung saya kenapa-napa karena sebelumnya tidak pernah begini.",
        ],
    },
    "case002": {
        "nurse_intro": "Dok, Kakek Purno datang kembali pagi ini ke Poli Jantung untuk kontrol rutin satu bulan pasca terapi aritmia dan hipertensi.",
        "doctor_intro": "Selamat pagi Kakek Purno, senang melihat Kakek tampak segar pagi ini. Bagaimana kabar dan kondisi jantung Kakek selama satu bulan terakhir?",
        "patient_opening": "Pagi Dok... alhamdulillah badan saya jauh lebih enak sekarang, dada sudah tidak berdebar-debar lagi seperti kunjungan bulan lalu.",
        "patient_responses": [
            "Obat antihipertensi dan obat jantung dari Dokter selalu saya minum teratur setiap pagi sesudah sarapan, tidak pernah sekalipun terlewat.",
            "Sekarang saya berkebun ringan saja sekitar 20 sampai 30 menit di pagi hari, dan napas saya sudah tidak cepat ngos-ngosan.",
            "Sensasi dada terasa mengganjal atau berdetak loncat yang dulu sering muncul sudah tidak pernah saya rasakan lagi.",
            "Tidak ada keluhan pusing, nyeri dada, maupun cepat lelah saat berjalan di sekitar rumah.",
            "Tidur malam saya juga jauh lebih nyenyak dan tidak pernah terbangun tiba-tiba karena sesak atau jantung berdebar.",
            "Hari ini saya datang sesuai jadwal untuk memastikan tekanan darah dan rekaman jantung saya sudah benar-benar stabil.",
        ],
    },
    "case003": {
        "nurse_intro": "Dok, Kakek Purno datang lagi sore ini dengan wajah tampak gelisah dan lemas, mengeluh jantungnya berdebar beruntun setelah menghentikan obatnya sendiri.",
        "doctor_intro": "Selamat sore Kakek Purno, silakan bersandar dan tarik napas perlahan dulu. Bisa ceritakan apa yang Kakek rasakan sejak kemarin?",
        "patient_opening": "Sore Dok... jantung saya rasanya jedag-jedug beruntun tidak karuan dan kepala terasa melayang sejak kemarin sore.",
        "patient_responses": [
            "Terus terang minggu lalu saya merasa badan sudah sembuh dan enak, jadi obat jantung serta darah tingginya saya hentikan sendiri tanpa lapor.",
            "Kemarin siang karena merasa sudah kuat, saya sempat mencangkul tanah agak lama di kebun belakang rumah.",
            "Tidak lama setelah itu dada langsung berdebar kencang berulang-ulang setiap beberapa detik disertai napas yang terasa agak pendek.",
            "Kepala terasa ringan dan kliyengan terutama kalau saya berdiri agak lama, meskipun saya belum sampai jatuh pingsan.",
            "Semalam tidur saya juga tidak tenang karena detak jantungnya terus terasa menghentak-hentak.",
            "Saya menyesal berhenti minum obat sendiri Dok, saya takut kondisi jantung saya bertambah parah.",
        ],
    },
    "case004": {
        "nurse_intro": "Dok, Ibu Siti mengeluh jantungnya berdebar cepat sejak tadi malam disertai badan demam dan terasa lemas.",
        "doctor_intro": "Selamat pagi Ibu Siti, saya dokter muda yang akan memeriksa Ibu hari ini. Selain berdebar, apa saja keluhan yang Ibu rasakan sejak semalam?",
        "patient_opening": "Pagi Dok... sejak semalam jantung saya rasanya berdetak cepat sekali, badan panas dingin, dan tenggorokan terasa kering.",
        "patient_responses": [
            "Dua hari terakhir saya memang agak meriang dan kurang minum air putih karena sibuk mengoreksi berkas ujian murid di sekolah.",
            "Detak jantungnya terasa berpacu cepat sekali, namun ketukannya masih terasa teratur dan tidak meloncat-loncat.",
            "Tidak ada nyeri dada yang menjalar ke lengan maupun punggung, dan saya tidak sampai pingsan atau pandangan gelap.",
            "Obat hipertensi dan diabetes melitus tetap saya minum sesuai jadwal, hanya saja hari ini badan terasa sangat lemas.",
            "Buang air kecil tadi pagi warnanya agak pekat karena sejak kemarin saya memang sedikit sekali minum air.",
            "Saya khawatir apakah demam dan dehidrasi ini yang memicu jantung saya berdetak secepat ini.",
        ],
    },
    "case005": {
        "nurse_intro": "Dok, Ibu Siti kembali kontrol dengan keluhan sensasi detak jantung seperti berhenti sejenak lalu menghentak keras di dada.",
        "doctor_intro": "Selamat pagi Ibu Siti, demamnya sudah mereda ya. Sekarang keluhan berdebarnya terasa seperti apa dan kapan sering muncul?",
        "patient_opening": "Pagi Dok... demam memang sudah hilang, tapi sekarang dada saya sering terasa seperti 'deg... berhenti sebentar... lalu jedug' keras.",
        "patient_responses": [
            "Keluhan itu muncul beberapa kali dalam satu jam, terutama saat saya sedang duduk beristirahat di sore hari setelah pulang mengajar.",
            "Kalau sedang berdiri mengajar di depan kelas saya jadi lebih cepat lelah dari biasanya dan harus sering duduk sebentar.",
            "Tidak ada sesak napas berat saat tidur telentang di malam hari, maupun pembengkakan pada kedua pergelangan kaki.",
            "Saya tidak sedang demam lagi dan asupan minum air putih sudah saya perbanyak sejak kunjungan kemarin.",
            "Riwayat hipertensi dan diabetes masih rutin saya obati, meskipun tekanan darah saya memang kadang masih naik saat kelelahan.",
            "Saya ingin memastikan apakah sensasi hentakan ini berbahaya dan perlu pemeriksaan lanjutan.",
        ],
    },
    "case006": {
        "nurse_intro": "Dok, Ibu Siti datang untuk evaluasi rutin bulanan setelah penyesuaian dosis obat hipertensi dan pemantauan irama jantung.",
        "doctor_intro": "Selamat pagi Ibu Siti, bagaimana kabar dan keluhan jantungnya setelah penyesuaian pengobatan bulan ini?",
        "patient_opening": "Pagi Dok... syukurlah bulan ini dada saya sudah tenang sekali, sensasi detak berhenti atau menghentak sudah tidak muncul lagi.",
        "patient_responses": [
            "Sekarang saya disiplin minum air putih yang cukup setiap hari, mengurangi teh kental, dan menjaga jam tidur lebih teratur.",
            "Saat mengajar berdiri di depan kelas pun stamina saya terasa jauh lebih stabil dan tidak cepat capek.",
            "Tidak ada lagi keluhan pusing, nyeri dada, maupun sesak napas saat beraktivitas sehari-hari.",
            "Obat antihipertensi dengan dosis yang baru juga cocok di badan saya tanpa keluhan lemas atau batuk.",
            "Setiap pagi saya merasa lebih bugar dan tenang saat memulai aktivitas.",
            "Hari ini saya datang kontrol rutin untuk memastikan hasil rekam jantung saya sudah kembali normal.",
        ],
    },
    "case007": {
        "nurse_intro": "Dok, Pak Budi pasien dengan riwayat penyakit jantung koroner datang pagi ini untuk kontrol rutin pasca pemasangan stent.",
        "doctor_intro": "Selamat pagi Pak Budi, bagaimana kondisi fisik dan keluhan jantung Bapak selama menjalani aktivitas harian di rumah?",
        "patient_opening": "Pagi Dok... sejauh ini kondisi saya stabil dan nyaman, tidak ada nyeri dada maupun sesak napas.",
        "patient_responses": [
            "Saya rutin jalan kaki santai selama 20 menit setiap pagi di sekitar kompleks tanpa keluhan dada terasa berat atau tertekan.",
            "Semua obat pengencer darah, penurun kolesterol, dan obat jantung selalu saya konsumsi tepat waktu sesuai jadwal.",
            "Denyut nadi yang sesekali saya raba sendiri saat beristirahat di rumah juga selalu terasa teratur.",
            "Tidak ada keluhan pusing, kaki bengkak, maupun terbangun sesak di malam hari.",
            "Pola makan rendah lemak dan rendah garam juga terus dijaga oleh istri saya di rumah.",
            "Hari ini saya datang sesuai jadwal kontrol untuk evaluasi berkala dan pemeriksaan EKG rutin.",
        ],
    },
    "case008": {
        "nurse_intro": "Dok, Pak Budi mengeluh jantungnya berdebar-debar saat berjalan agak cepat disertai rasa tidak nyaman di dada sejak dua hari lalu.",
        "doctor_intro": "Selamat pagi Pak Budi, keluhan berdebar dan dada tidak nyamannya muncul saat sedang apa dan bagaimana rasanya?",
        "patient_opening": "Pagi Dok... dua hari ini kalau saya berjalan agak cepat atau naik tangga sedikit, jantung langsung berdebar tidak beraturan.",
        "patient_responses": [
            "Dada terasa agak berat dan kurang nyaman, meskipun tidak sampai nyeri tajam yang menjalar seperti serangan jantung dulu.",
            "Begitu saya berhenti dan duduk beristirahat sekitar 5 sampai 10 menit, debarannya perlahan mulai mereda.",
            "Tidak ada keringat dingin hebat, mual, muntah, maupun pandangan gelap seperti mau pingsan.",
            "Belakangan ini saya memang agak kelelahan fisik karena ikut membantu merapikan barang pindahan di rumah anak saya.",
            "Obat jantung rutin tetap saya minum, hanya saja jam istirahat siang saya berkurang dua hari terakhir.",
            "Karena punya riwayat penyempitan pembuluh darah koroner, saya segera periksa agar tidak terjadi komplikasi.",
        ],
    },
    "case009": {
        "nurse_intro": "Dok, Pak Budi masuk ke ruang pemeriksaan dengan wajah pucat, berkeringat dingin, dan mengeluh jantungnya berpacu sangat kencang!",
        "doctor_intro": "Pak Budi, tetap tenang dan tarik napas perlahan. Sejak berapa menit lalu jantung Bapak berdebar sekencang ini?",
        "patient_opening": "Dok... dada saya berdebar kencang sekali seperti mau meledak sejak 20 menit lalu, pandangan saya mulai berkunang-kunang!",
        "patient_responses": [
            "Tiba-tiba saja saat sedang duduk di ruang tunggu dada terasa bergetar sangat cepat dan napas langsung terasa sesak.",
            "Kepala terasa sangat ringan seperti hampir pingsan dan seluruh badan keluar keringat dingin.",
            "Dada bagian tengah terasa tertekan berat dan sama sekali tidak membaik meskipun saya sudah duduk diam.",
            "Tangan dan ujung jari saya terasa dingin serta gemetar lemas.",
            "Debarannya terasa jauh lebih cepat dan lebih berat dibandingkan keluhan saat kontrol sebelumnya.",
            "Tolong segera ditangani Dok, saya merasa lemas sekali dan pandangan mulai kabur.",
        ],
    },
    "case010": {
        "nurse_intro": "Dok, Mbak Rina mahasiswi datang berkonsultasi karena merasa denyut nadinya berubah-ubah cepat dan lambat mengikuti napas.",
        "doctor_intro": "Selamat pagi Mbak Rina, silakan ceritakan apa yang membuat Mbak khawatir dengan irama detak jantungnya?",
        "patient_opening": "Pagi Dok... kemarin waktu iseng meraba nadi di pergelangan tangan, saya sadar detaknya agak cepat pas tarik napas lalu melambat pas buang napas.",
        "patient_responses": [
            "Saya tidak merasakan nyeri dada, sesak napas, maupun jantung berdebar keras saat beraktivitas sehari-hari.",
            "Saya masih kuat berjalan cepat di kampus dan naik tangga ke lantai tiga tanpa cepat lelah.",
            "Tidak pernah ada riwayat pingsan, pusing mendadak, maupun pandangan berkunang-kunang.",
            "Saat sedang sibuk beraktivitas justru saya tidak merasakan keluhan apa-apa di dada.",
            "Saya tidak memiliki riwayat penyakit jantung bawaan ataupun tekanan darah tinggi.",
            "Saya hanya cemas dan penasaran apakah irama nadi yang berubah mengikuti napas ini termasuk kelainan jantung.",
        ],
    },
    "case011": {
        "nurse_intro": "Dok, Mbak Rina kembali lagi dengan keluhan jantung berdebar sesekali setelah begadang mengerjakan skripsi dan minum kopi.",
        "doctor_intro": "Selamat pagi Mbak Rina, bagaimana keluhan berdebarnya kali ini? Apa pemicu yang Mbak rasakan sebelum keluhan muncul?",
        "patient_opening": "Pagi Dok... sejak semalam jantung saya sering terasa berdetak lebih awal secara tiba-tiba, rasanya seperti kaget di dada.",
        "patient_responses": [
            "Semalam saya memang begadang sampai jam tiga pagi menyusun bab akhir skripsi dan minum tiga gelas kopi hitam supaya melek.",
            "Sensasi detak loncat itu muncul sesekali saja lalu iramanya kembali normal, tidak berpacu terus-menerus.",
            "Tidak ada nyeri dada, sesak napas, maupun keringat dingin.",
            "Kepala tidak pusing dan saya masih bisa berjalan kaki seperti biasa ke klinik.",
            "Sebelumnya saya tidak pernah mengonsumsi obat-obatan atau suplemen penambah stamina.",
            "Saya jadi makin panik karena takut keluhan ini mengganggu persiapan sidang skripsi saya minggu depan.",
        ],
    },
    "case012": {
        "nurse_intro": "Dok, Mbak Rina datang untuk kontrol setelah menjalankan saran mengurangi kafein dan memperbaiki jam tidur.",
        "doctor_intro": "Selamat pagi Mbak Rina, wajahnya tampak jauh lebih segar hari ini. Bagaimana keluhan berdebarnya setelah berhenti minum kopi?",
        "patient_opening": "Pagi Dok... benar kata Dokter, setelah saya stop kopi dan tidur cukup tujuh jam sehari, detak loncatnya sudah hilang sama sekali.",
        "patient_responses": [
            "Selama dua minggu terakhir dada terasa tenang meskipun saya sedang padat menyusun revisi skripsi.",
            "Sekarang saya mengganti kebiasaan minum kopi dengan air putih yang cukup dan sesekali teh herbal tanpa kafein.",
            "Tidak ada lagi rasa berdebar kaget, panik, pusing, maupun cepat lelah saat beraktivitas di kampus.",
            "Pola makan saya juga sudah kembali teratur tiga kali sehari tanpa begadang lewat tengah malam.",
            "Stamina tubuh terasa jauh lebih bugar saat bangun tidur di pagi hari.",
            "Terima kasih banyak Dok, saya datang untuk memastikan rekam EKG saya hari ini sudah kembali normal.",
        ],
    },
    "case013": {
        "nurse_intro": "Dok, Pak Hendra datang mengeluh jantungnya berdebar sangat acak dan tidak beraturan disertai badan cepat lelah.",
        "doctor_intro": "Selamat pagi Pak Hendra, sudah berapa lama Bapak merasakan irama jantung yang berdebar tidak beraturan ini?",
        "patient_opening": "Pagi Dok... sudah sekitar tiga hari ini dada saya terasa bergetar tidak karuan, kadang cepat kadang lambat tanpa pola sama sekali.",
        "patient_responses": [
            "Kalau dipakai mengangkat barang dagangan di toko, napas saya langsung terasa pendek dan badan cepat lemas.",
            "Saya memang punya riwayat gangguan katup mitral jantung dan tekanan darah tinggi sejak beberapa tahun lalu.",
            "Tidak ada nyeri dada hebat atau pingsan, tetapi rasa berdebar acak ini sangat mengganggu terutama saat duduk beristirahat.",
            "Kedua kaki tidak tampak bengkak, hanya saja tenaga saya terasa turun drastis minggu ini.",
            "Saat saya coba raba denyut nadi di pergelangan tangan, ketukannya terasa loncat-loncat tidak beraturan.",
            "Saya khawatir irama yang kacau ini bisa memicu komplikasi pada jantung saya.",
        ],
    },
    "case014": {
        "nurse_intro": "Dok, Pak Hendra datang dengan napas agak memburu dan mengeluh jantungnya berpacu sangat cepat serta tidak beraturan sejak pagi.",
        "doctor_intro": "Selamat pagi Pak Hendra, silakan duduk bersandar dulu. Keluhan berdebar cepat dan sesaknya mulai memberat sejak kapan?",
        "patient_opening": "Pagi Dok... sejak pagi tadi debaran jantung saya terasa jauh lebih kencang dan berantakan dari biasanya, dada juga terasa sesak.",
        "patient_responses": [
            "Berjalan pelan dari tempat parkir ke ruang poli saja saya sudah harus berhenti dua kali untuk mengatur napas.",
            "Rasanya seperti ada banyak detakan kecil yang tumpang tindih dengan sangat cepat di dalam dada.",
            "Kepala terasa agak berat dan badan lemas, meskipun saya masih sadar penuh dan tidak ada nyeri dada tajam.",
            "Kemarin malam saya sempat kurang tidur karena mengurus kiriman barang dan lupa minum obat sore hari.",
            "Tidak ada batuk berdahak maupun demam sebelum keluhan sesak ini muncul.",
            "Saya merasa tidak kuat bekerja hari ini sehingga langsung meminta anak saya mengantar ke rumah sakit.",
        ],
    },
    "case015": {
        "nurse_intro": "Dok, Pak Hendra datang kontrol setelah mendapatkan obat pengendali laju denyut jantung dari poli kardiologi.",
        "doctor_intro": "Selamat pagi Pak Hendra, bagaimana napas dan debaran jantung Bapak setelah rutin mengonsumsi obat pengendali nadi?",
        "patient_opening": "Pagi Dok... napas saya sudah jauh lebih lega dan dada tidak lagi berpacu kencang seperti kunjungan minggu lalu.",
        "patient_responses": [
            "Sekarang saya sudah bisa kembali menjaga toko dan berjalan santai tanpa ngos-ngosan.",
            "Memang sesekali masih terasa sedikit tidak rata kalau nadinya diraba, tapi lajunya sudah jauh lebih tenang dan tidak mengganggu.",
            "Obat pengendali detak jantung dan obat pengencer darah saya minum teratur setiap hari tanpa pernah lupa.",
            "Tidak ada keluhan pusing, memar-memar, perdarahan gusi, maupun sesak napas saat tidur malam.",
            "Aktivitas ringan di rumah sudah bisa saya lakukan kembali dengan nyaman.",
            "Hari ini saya datang kontrol rutin untuk memantau frekuensi denyut jantung saya.",
        ],
    },
    "case016": {
        "nurse_intro": "Dok, Bu Ratna masuk dengan keluhan jantung berdebar sangat kencang yang muncul mendadak saat rapat pagi tadi.",
        "doctor_intro": "Selamat pagi Bu Ratna, tarik napas pelan-pelan dulu ya. Bagaimana awal mula jantung Ibu berdebar sekencang ini?",
        "patient_opening": "Pagi Dok... sekitar 30 menit lalu saat sedang presentasi rapat di kantor, jantung saya tiba-tiba berpacu kencang sekali seperti genderang!",
        "patient_responses": [
            "Munculnya benar-benar mendadak dalam hitungan detik, tanpa didahului demam, nyeri dada, ataupun aktivitas fisik berat.",
            "Dada terasa penuh dan bergetar sangat cepat dengan irama yang teratur, pembuluh di leher juga terasa ikut berdenyut kencang.",
            "Kepala terasa agak melayang dan kedua tangan gemetar cemas, namun saya masih sadar penuh dan tidak pingsan.",
            "Dulu pernah mengalami serangan serupa selama beberapa menit lalu berhenti sendiri, tapi kali ini sudah setengah jam belum mereda.",
            "Saya tidak minum kopi berlebihan pagi ini dan tidak memiliki riwayat tekanan darah tinggi.",
            "Karena detaknya tidak kunjung melambat, rekan kantor langsung mengantar saya ke rumah sakit.",
        ],
    },
    "case017": {
        "nurse_intro": "Dok, Bu Ratna datang kontrol pasca penanganan episode takikardia supraventrikel minggu lalu.",
        "doctor_intro": "Selamat pagi Bu Ratna, bagaimana kondisi jantung Ibu setelah episode berdebar kencang minggu lalu berhasil ditangani?",
        "patient_opening": "Pagi Dok... sejak ditangani di rumah sakit minggu lalu, irama jantung saya kembali tenang dan normal.",
        "patient_responses": [
            "Selama seminggu penuh ini tidak ada lagi serangan jantung berdebar mendadak meskipun pekerjaan di bank cukup padat.",
            "Saya sudah rutin mempraktikkan teknik relaksasi napas dalam saat mulai merasa tegang di kantor.",
            "Saya juga sudah menghentikan konsumsi teh pekat, kopi, dan minuman berenergi.",
            "Tidur malam jauh lebih berkualitas dan rasa cemas berlebihan sudah berkurang banyak.",
            "Tidak ada keluhan pusing, sesak napas, maupun rasa penuh di leher.",
            "Saya ingin memastikan kondisi rekam jantung hari ini sebelum kembali bekerja penuh seperti biasa.",
        ],
    },
    "case018": {
        "nurse_intro": "Dok, Bu Ratna kembali berkonsultasi karena sesekali merasakan denyut awal ringan saat lembur akhir bulan.",
        "doctor_intro": "Selamat pagi Bu Ratna, apa yang Ibu rasakan akhir-akhir ini? Apakah serangan berdebar kencang seperti dulu muncul lagi?",
        "patient_opening": "Pagi Dok... tidak sampai berpacu kencang terus-menerus seperti dulu, tapi dua hari ini sesekali terasa seperti ada satu detak yang muncul lebih cepat.",
        "patient_responses": [
            "Keluhan itu muncul terutama saat saya lembur tutup buku akhir bulan dan kurang beristirahat.",
            "Hanya berupa satu kali detak awal ringan seperti 'deg' singkat lalu irama langsung kembali normal seperti biasa.",
            "Tidak disertai sesak napas, nyeri dada, denyut di leher, maupun kepala pusing.",
            "Saya tetap menghindari kopi dan minuman berkafein sesuai saran dokter.",
            "Aktivitas harian tetap bisa berjalan lancar tanpa hambatan fisik.",
            "Saya datang kontrol lebih awal agar bisa dievaluasi sebelum berkembang menjadi serangan berdebar panjang lagi.",
        ],
    },
    "case019": {
        "nurse_intro": "Dok, Pak Slamet pensiunan guru olahraga mengeluh kepala sering terasa melayang dan denyut nadinya melambat sejak tiga hari lalu.",
        "doctor_intro": "Selamat pagi Pak Slamet, keluhan pusing melayangnya muncul pada kondisi seperti apa dan sejak kapan dirasakan?",
        "patient_opening": "Pagi Dok... sejak tiga hari ini kepala saya sering terasa ringan seperti melayang, terutama saat bangun dari duduk atau berdiri lama.",
        "patient_responses": [
            "Waktu saya hitung nadi di pergelangan tangan memakai stopwatch, denyutnya cuma sekitar 45 sampai 50 kali per menit.",
            "Dulu waktu masih aktif melatih olahraga memang nadi istirahat saya agak lambat, tapi sekarang disertai badan cepat lemas dan mudah mengantuk.",
            "Saya tidak sampai jatuh pingsan dan tidak merasakan nyeri dada maupun sesak napas.",
            "Kalau sedang duduk tenang keluhan melayangnya berkurang, namun muncul lagi begitu saya berdiri berjalan.",
            "Saya tidak sedang mengonsumsi obat penurun tekanan darah, obat tidur, maupun obat jantung apa pun.",
            "Istri saya menyarankan segera periksa karena khawatir detak jantung saya terlalu lambat untuk usia 70 tahun.",
        ],
    },
    "case020": {
        "nurse_intro": "Dok, Pak Slamet kembali dengan keluhan lemas yang menetap dan denyut nadi masih lambat di kisaran 50 kali per menit.",
        "doctor_intro": "Selamat pagi Pak Slamet, bagaimana keluhan pusing dan lemasnya hari ini? Apakah sudah ada perubahan dibanding kunjungan kemarin?",
        "patient_opening": "Pagi Dok... badan masih terasa lemas dan kepala agak berat kalau dipakai berjalan agak jauh di halaman rumah.",
        "patient_responses": [
            "Denyut nadi saya tetap lambat dan teratur di angka 50-an meskipun saya sudah mencoba berjalan ringan.",
            "Kalau berdiri terlalu cepat dari kursi, pandangan sempat berkunang-kunang selama beberapa detik.",
            "Tidak ada nyeri dada yang menjalar maupun sesak napas saat berbaring tidur.",
            "Nafsu makan baik dan kebutuhan cairan harian selalu tercukupi.",
            "Tidak ada riwayat demam atau infeksi sebelum keluhan lemas ini muncul.",
            "Saya berharap hari ini bisa diketahui pasti sumber kelainan irama nadi saya agar penanganannya tepat.",
        ],
    },
    "case021": {
        "nurse_intro": "Dok, Pak Slamet datang untuk evaluasi lanjutan setelah mendapatkan tatalaksana dan pemantauan irama jantung.",
        "doctor_intro": "Selamat pagi Pak Slamet, tampak jauh lebih bertenaga hari ini. Bagaimana keluhan pusing melayangnya sekarang?",
        "patient_opening": "Pagi Dok... alhamdulillah kepala sudah tidak melayang lagi dan badan terasa jauh lebih segar serta bertenaga.",
        "patient_responses": [
            "Sekarang saat bangun dari tidur atau berdiri dari kursi, pandangan sudah jernih dan tidak pernah berkunang-kunang lagi.",
            "Denyut nadi yang saya pantau setiap pagi di rumah sudah kembali naik ke kisaran 65 sampai 70 kali per menit.",
            "Saya sudah bisa jalan pagi santai selama 30 menit di taman tanpa rasa lemas atau mengantuk berlebihan.",
            "Tidak ada keluhan berdebar, nyeri dada, maupun sesak napas.",
            "Saya rutin minum air putih yang cukup dan mengikuti seluruh anjuran dokter spesialis jantung.",
            "Hari ini saya datang kontrol rutin untuk mengecek rekaman EKG evaluasi.",
        ],
    },
    "case022": {
        "nurse_intro": "Dok, Mas Dimas datang pagi ini untuk pemeriksaan kesehatan berkala (medical check-up) rutin dari kantornya.",
        "doctor_intro": "Selamat pagi Mas Dimas, ada keluhan fisik tertentu yang dirasakan akhir-akhir ini atau murni pemeriksaan rutin tahunan?",
        "patient_opening": "Pagi Dok... murni medical check-up tahunan dari kantor saja Dok, sejauh ini tidak ada keluhan berarti di dada maupun badan.",
        "patient_responses": [
            "Aktivitas kerja harian berjalan lancar, tidak pernah merasakan nyeri dada, berdebar, maupun sesak napas.",
            "Kalau naik tangga ke lantai tiga kantor juga masih kuat tanpa ngos-ngosan atau cepat lelah.",
            "Tidak ada riwayat pingsan mendadak maupun riwayat penyakit jantung bawaan dalam keluarga.",
            "Memang pekerjaan saya sebagai desainer grafis sering membuat jam tidur agak malam, tapi saat ini kondisi tubuh terasa fit.",
            "Tekanan darah saat diperiksa perawat tadi juga dalam batas normal.",
            "Saya hanya ingin melengkapi pemeriksaan rekam jantung sesuai standar check-up perusahaan.",
        ],
    },
    "case023": {
        "nurse_intro": "Dok, Mas Dimas datang kembali mengeluh jantungnya sering berdegup kencang sesekali setelah lembur dan merokok.",
        "doctor_intro": "Selamat pagi Mas Dimas, apa yang membuat Mas datang hari ini? Keluhan berdegupnya terasa seperti apa?",
        "patient_opening": "Pagi Dok... seminggu ini dada saya sering terasa 'jedug' sekali-sekali saat sedang duduk mendesain di depan komputer.",
        "patient_responses": [
            "Bulan ini memang banyak proyek kejar tayang sehingga saya sering lembur sampai jam dua atau tiga dini hari.",
            "Kebiasaan merokok dan minum kopi manis juga meningkat cukup banyak selama lembur.",
            "Sensasi detak menghentak itu muncul sporadis beberapa kali sehari, disusul jeda singkat lalu kembali normal.",
            "Tidak disertai nyeri dada menjalar, sesak napas, keringat dingin, maupun kepala pusing.",
            "Saat dipakai olahraga ringan justru keluhannya jarang terasa, lebih sering muncul waktu duduk diam malam hari.",
            "Saya agak khawatir karena saat medical check-up bulan lalu hasil EKG saya masih normal.",
        ],
    },
    "case024": {
        "nurse_intro": "Dok, Mas Dimas mengeluh debaran jantungnya kini terasa berpola teratur setiap beberapa detik saat mengalami stres kerja.",
        "doctor_intro": "Selamat pagi Mas Dimas, bagaimana perkembangan keluhan berdebarnya dibandingkan kunjungan sebelumnya?",
        "patient_opening": "Pagi Dok... sekarang rasanya lebih sering dari minggu lalu, hampir setiap dua detak biasa langsung disusul satu detak keras.",
        "patient_responses": [
            "Pola berdebarnya terasa berulang-ulang teratur terutama saat tenggat waktu pekerjaan menumpuk dan pikiran sedang tegang.",
            "Dada terasa agak kurang nyaman dan membuat saya sulit berkonsentrasi saat bekerja.",
            "Tidak ada pingsan, pandangan gelap, nyeri dada menjalar, maupun sesak napas berat.",
            "Kopi sudah mulai saya kurangi, namun saya akui belum berhasil berhenti merokok sepenuhnya.",
            "Jam tidur juga masih belum teratur karena menyelesaikan revisi klien.",
            "Saya datang kembali karena pola detak loncatnya terasa jauh lebih sering daripada sebelumnya.",
        ],
    },
    "case025": {
        "nurse_intro": "Dok, Bu Endang mengeluh jantungnya berdebar cepat namun iramanya terasa teratur disertai badan mudah lelah.",
        "doctor_intro": "Selamat pagi Bu Endang, silakan ceritakan keluhan berdebar dan mudah lelah yang Ibu rasakan akhir-akhir ini.",
        "patient_opening": "Pagi Dok... sejak empat hari lalu dada saya terasa berdebar cepat terus-menerus, dan kalau naik tangga langsung terasa capek.",
        "patient_responses": [
            "Debarannya terasa cepat tetapi ketukannya teratur, tidak acak-acakan.",
            "Saya memang punya riwayat tekanan darah tinggi lama dan dulu pernah dibilang ruang serambi jantung saya agak melebar.",
            "Tidak ada nyeri dada tajam maupun pingsan, hanya napas terasa agak pendek saat menyapu atau naik tangga rumah.",
            "Kedua kaki tidak bengkak dan saya masih bisa tidur menggunakan satu bantal.",
            "Obat darah tinggi tetap saya minum setiap hari, namun keluhan berdebar cepat seperti ini baru pertama kali muncul.",
            "Saya khawatir tekanan darah tinggi saya mulai memengaruhi irama listrik jantung.",
        ],
    },
    "case026": {
        "nurse_intro": "Dok, Bu Endang kembali kontrol karena debaran jantungnya berubah menjadi sangat acak dan tidak beraturan sejak kemarin.",
        "doctor_intro": "Selamat pagi Bu Endang, apa perbedaan keluhan berdebar yang Ibu rasakan hari ini dibandingkan kunjungan sebelumnya?",
        "patient_opening": "Pagi Dok... sejak kemarin pagi detak jantung saya berubah menjadi berantakan sekali, cepat dan tidak ada polanya sama sekali.",
        "patient_responses": [
            "Dada terasa tidak nyaman dan napas terasa lebih pendek saat berjalan dari kamar ke ruang tamu.",
            "Saya juga merasa lebih lemas dan cemas karena iramanya terasa sangat kacau, berbeda dengan yang teratur kemarin.",
            "Tidak ada nyeri dada hebat, keringat dingin, maupun kelemahan pada anggota gerak.",
            "Saya tidak mengonsumsi minuman berkafein atau obat flu bebas sebelum keluhan ini muncul.",
            "Obat antihipertensi tetap saya konsumsi rutin setiap pagi.",
            "Saya segera datang kontrol karena merasakan perubahan irama jantung yang sangat jelas.",
        ],
    },
    "case027": {
        "nurse_intro": "Dok, Bu Endang datang pagi ini untuk pemeriksaan darah dan kontrol, namun tampak tegang dan jantungnya berdebar cepat.",
        "doctor_intro": "Selamat pagi Bu Endang, tenang dulu ya Bu. Apa yang membuat Ibu tampak tegang dan berdebar pagi ini?",
        "patient_opening": "Pagi Dok... jantung saya langsung berdebar cepat sejak tadi menunggu giliran pengambilan darah, saya memang selalu tegang kalau lihat jarum suntik.",
        "patient_responses": [
            "Tadi pagi di rumah sebelum berangkat ke rumah sakit, detak jantung saya tenang dan biasa saja.",
            "Debarannya terasa cepat dan teratur, tanpa ada rasa meloncat-loncat atau acak seperti kunjungan lalu.",
            "Tidak ada sesak napas, pusing melayang, maupun nyeri dada.",
            "Tangan saya memang sedikit berkeringat dingin karena gugup menunggu dipanggil petugas laboratorium.",
            "Biasanya begitu pemeriksaan selesai dan saya duduk tenang sebentar, debarannya perlahan melambat sendiri.",
            "Hari ini saya tetap menjalani rekam EKG sesuai jadwal evaluasi dari poli.",
        ],
    },
    "case028": {
        "nurse_intro": "Dok, Pak Darmawan mengeluh badan terasa lesu dan denyut nadinya melambat sejak dosis obat jantungnya dinaikkan.",
        "doctor_intro": "Selamat pagi Pak Darmawan, bisa ceritakan sejak kapan badan terasa lesu dan nadi melambat seperti ini?",
        "patient_opening": "Pagi Dok... sejak lima hari lalu setelah dosis obat penurun detak jantung saya dinaikkan, badan rasanya lemas dan kurang bertenaga.",
        "patient_responses": [
            "Setiap pagi saya cek menggunakan tensimeter digital di rumah, denyut nadi selalu berada di angka 50 sampai 54 kali per menit.",
            "Kalau bangun mendadak dari kursi kerja, kepala terasa agak berat sesaat sebelum seimbang kembali.",
            "Tidak ada nyeri dada, sesak napas, maupun pingsan.",
            "Irama nadinya tetap teratur, hanya saja ketukannya terasa jauh lebih lambat dari kebiasaan saya.",
            "Saya tetap meminum obat sesuai resep dokter tanpa mengubah dosis sendiri.",
            "Saya datang berkonsultasi untuk menanyakan apakah dosis obat jantung saya perlu disesuaikan kembali.",
        ],
    },
    "case029": {
        "nurse_intro": "Dok, Pak Darmawan kembali kontrol dengan keluhan berdebar keras tidak beraturan disertai rasa tidak nyaman di dada.",
        "doctor_intro": "Selamat pagi Pak Darmawan, keluhan berdebar kerasnya muncul dalam situasi seperti apa dan seberapa sering?",
        "patient_opening": "Pagi Dok... dua hari terakhir dada saya sering terasa berdebar keras tidak beraturan, seperti ada beberapa hentakan berbeda yang muncul bergantian.",
        "patient_responses": [
            "Keluhan muncul baik saat beraktivitas ringan di kantor maupun saat sedang duduk tenang membaca koran di rumah.",
            "Dada terasa agak sesak dan kurang nyaman setiap kali hentakan yang tidak beraturan itu muncul beruntun.",
            "Saya memang memiliki riwayat penyempitan pembuluh darah jantung dan hipertensi yang sudah lama diterapi.",
            "Belum sampai pingsan atau pandangan gelap, tetapi rasa lelahnya terasa jauh lebih berat dari biasanya.",
            "Tidak ada demam maupun gangguan pencernaan dalam beberapa hari terakhir.",
            "Saya merasa perlu evaluasi segera karena hentakannya terasa lebih beragam dan sering daripada bulan lalu.",
        ],
    },
    "case030": {
        "nurse_intro": "Dok, Pak Darmawan masuk IGD dengan keluhan nyeri dada, berdebar sangat hebat, keringat dingin, dan pandangan mulai gelap!",
        "doctor_intro": "Pak Darmawan, tetap sadar dan ikuti instruksi saya ya. Sejak kapan nyeri dada dan debaran hebat ini muncul?",
        "patient_opening": "Dok... dada saya nyeri sekali dan berdebar sangat kencang sejak 15 menit lalu, pandangan saya mulai gelap seperti mau pingsan!",
        "patient_responses": [
            "Tiba-tiba dada terasa berpacu luar biasa cepat disertai nyeri tumpul yang menekan berat di bagian tengah dada.",
            "Seluruh badan langsung keluar keringat dingin dan napas terasa sangat berat serta pendek.",
            "Kedua tangan dan kaki terasa dingin serta lemas sekali untuk digerakkan.",
            "Keluhan ini muncul mendadak saat saya sedang duduk dan sama sekali tidak berkurang dengan istirahat.",
            "Saya memiliki riwayat gangguan otot jantung akibat penyempitan pembuluh koroner.",
            "Tolong segera ditolong Dok, kepala saya sangat pusing dan hampir tidak kuat duduk.",
        ],
    },
}


def main() -> None:
    updated = 0
    for case_id, dialogue_payload in RICH_DIALOGUES.items():
        case_file = CASES_DIR / case_id / "case.json"
        if not case_file.exists():
            print(f"⚠️ Lewati {case_id}: {case_file} tidak ditemukan.")
            continue

        data = json.loads(case_file.read_text(encoding="utf-8"))
        data["dialogue"] = dialogue_payload

        case_file.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        updated += 1

    print(f"✅ Berhasil memperkaya percakapan anamnesis pada {updated} kasus (case001 - case030) tanpa mengubah data klinis maupun kunci penilaian.")


if __name__ == "__main__":
    main()