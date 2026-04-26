from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# ============================================================
# KNOWLEDGE BASE — List of Dictionary (Rule-Based)
# Setiap rule berisi: gejala, diagnosa, deskripsi, solusi
# ============================================================
rules = [
    {
        "id": "insomnia_stress",
        "gejala": ["sulit_tidur", "cemas", "pikiran_berlebih"],
        "diagnosa": "Insomnia Akibat Stres & Kecemasan",
        "deskripsi": (
            "Gangguan tidur yang disebabkan oleh tekanan pikiran berlebih, "
            "kecemasan, dan overthinking. Kondisi ini membuat otak tetap aktif "
            "saat seharusnya beristirahat, sehingga sulit untuk tertidur."
        ),
        "solusi": [
            "Lakukan teknik relaksasi seperti deep breathing atau meditasi sebelum tidur",
            "Tulis jurnal harian untuk mengosongkan pikiran sebelum tidur",
            "Hindari memikirkan masalah berat 1 jam sebelum tidur",
            "Coba teknik 4-7-8 breathing untuk menenangkan sistem saraf",
            "Pertimbangkan konsultasi dengan psikolog jika kecemasan berlanjut"
        ],
        "tingkat": "Sedang",
        "warna": "#e74c3c"
    },
    {
        "id": "screen_addiction",
        "gejala": ["sulit_tidur", "hp_sebelum_tidur", "lelah_bangun"],
        "diagnosa": "Gangguan Tidur Akibat Screen Time Berlebih",
        "deskripsi": (
            "Paparan cahaya biru dari layar HP/gadget menghambat produksi melatonin "
            "(hormon tidur), sehingga otak tidak menyadari bahwa sudah waktunya tidur. "
            "Ini menyebabkan sulit tidur dan kualitas tidur yang buruk."
        ),
        "solusi": [
            "Matikan semua layar elektronik minimal 60 menit sebelum tidur",
            "Aktifkan mode malam / blue light filter di HP",
            "Ganti kebiasaan scroll HP dengan membaca buku fisik",
            "Letakkan HP di luar kamar tidur saat malam",
            "Gunakan alarm jam tradisional agar tidak tergantung HP"
        ],
        "tingkat": "Ringan",
        "warna": "#f39c12"
    },
    {
        "id": "sleep_disorder_irregular",
        "gejala": ["tidur_tidak_teratur", "lelah_bangun", "sering_terbangun"],
        "diagnosa": "Gangguan Ritme Sirkadian (Circadian Rhythm Disorder)",
        "deskripsi": (
            "Jam biologis tubuh terganggu akibat pola tidur yang tidak konsisten. "
            "Tubuh memiliki jam internal (sirkadian) yang mengatur siklus tidur-bangun. "
            "Ketika pola ini kacau, kualitas tidur menurun drastis dan tubuh selalu terasa lelah."
        ),
        "solusi": [
            "Tetapkan jam tidur dan bangun yang sama setiap hari, termasuk akhir pekan",
            "Hindari tidur siang terlalu lama (maks 20-30 menit)",
            "Paparan sinar matahari pagi selama 15-30 menit untuk reset jam biologis",
            "Buat rutinitas malam yang konsisten (mandi, baca, tidur)",
            "Hindari kafein setelah jam 14.00"
        ],
        "tingkat": "Sedang",
        "warna": "#9b59b6"
    },
    {
        "id": "sleep_apnea",
        "gejala": ["sering_terbangun", "lelah_bangun", "mendengkur"],
        "diagnosa": "Kemungkinan Sleep Apnea",
        "deskripsi": (
            "Sleep apnea adalah kondisi di mana pernapasan berhenti sejenak saat tidur, "
            "menyebabkan tubuh terbangun berulang kali untuk memulihkan napas. "
            "Kondisi ini serius dan dapat meningkatkan risiko penyakit jantung jika tidak ditangani."
        ),
        "solusi": [
            "Segera konsultasikan ke dokter spesialis tidur (sleep specialist)",
            "Hindari tidur telentang, coba posisi miring",
            "Jaga berat badan ideal karena obesitas memperburuk sleep apnea",
            "Hindari alkohol dan obat penenang sebelum tidur",
            "Pertimbangkan pemeriksaan polisomnografi (sleep study)"
        ],
        "tingkat": "Berat",
        "warna": "#c0392b"
    },
    {
        "id": "poor_sleep_hygiene",
        "gejala": ["hp_sebelum_tidur", "tidur_tidak_teratur", "lelah_bangun"],
        "diagnosa": "Higiene Tidur yang Buruk (Poor Sleep Hygiene)",
        "deskripsi": (
            "Kebiasaan dan lingkungan tidur yang tidak mendukung kualitas tidur yang baik. "
            "Ini mencakup kebiasaan menggunakan gadget, jadwal tidur yang tidak teratur, "
            "dan gaya hidup yang tidak mendukung tidur berkualitas."
        ),
        "solusi": [
            "Buat jadwal tidur yang konsisten setiap hari",
            "Ciptakan lingkungan tidur yang nyaman: gelap, sejuk, dan tenang",
            "Hindari makan berat 2-3 jam sebelum tidur",
            "Lakukan olahraga ringan di pagi atau sore hari",
            "Kurangi konsumsi kafein dan gula di sore hari"
        ],
        "tingkat": "Ringan",
        "warna": "#2980b9"
    },
    {
        "id": "anxiety_insomnia",
        "gejala": ["cemas", "sering_terbangun", "pikiran_berlebih", "sulit_tidur"],
        "diagnosa": "Insomnia Kronik Akibat Gangguan Kecemasan",
        "deskripsi": (
            "Kombinasi kecemasan tinggi dan insomnia yang saling memperburuk satu sama lain. "
            "Kecemasan membuat tidur sulit, dan kurang tidur meningkatkan kecemasan. "
            "Siklus ini perlu ditangani secara komprehensif."
        ),
        "solusi": [
            "Konsultasikan dengan psikiater atau psikolog klinis",
            "Pertimbangkan Cognitive Behavioral Therapy for Insomnia (CBT-I)",
            "Praktikkan mindfulness meditation secara rutin",
            "Batasi waktu di tempat tidur hanya untuk tidur (sleep restriction therapy)",
            "Hindari mengecek jam saat terbangun malam hari"
        ],
        "tingkat": "Berat",
        "warna": "#8e44ad"
    },
    {
        "id": "lifestyle_fatigue",
        "gejala": ["lelah_bangun", "tidur_tidak_teratur", "sulit_tidur"],
        "diagnosa": "Kelelahan Kronik Akibat Pola Hidup",
        "deskripsi": (
            "Kelelahan yang terus-menerus akibat kombinasi pola tidur tidak teratur "
            "dan gaya hidup yang tidak seimbang. Tubuh tidak mendapatkan pemulihan "
            "yang cukup, sehingga energi selalu rendah."
        ),
        "solusi": [
            "Prioritaskan tidur 7-9 jam per malam secara konsisten",
            "Evaluasi dan seimbangkan pola makan, olahraga, dan istirahat",
            "Kurangi aktivitas yang menguras energi secara berlebihan",
            "Pertimbangkan suplemen magnesium atau vitamin D (konsultasi dokter)",
            "Lakukan pemeriksaan kesehatan untuk menyingkirkan penyebab medis"
        ],
        "tingkat": "Sedang",
        "warna": "#16a085"
    }
]

# ============================================================
# DAFTAR PERTANYAAN (Symptoms Questions)
# ============================================================
pertanyaan = [
    {"id": "sulit_tidur",      "teks": "Apakah Anda sulit tertidur di malam hari?",
     "icon": "🌙",             "detail": "Membutuhkan lebih dari 30 menit untuk tertidur"},
    {"id": "sering_terbangun", "teks": "Apakah Anda sering terbangun di tengah malam?",
     "icon": "⏰",             "detail": "Terbangun 2 kali atau lebih dalam semalam"},
    {"id": "cemas",            "teks": "Apakah Anda merasa cemas atau gelisah sebelum tidur?",
     "icon": "😰",             "detail": "Perasaan khawatir atau takut yang muncul menjelang tidur"},
    {"id": "pikiran_berlebih", "teks": "Apakah Anda sering overthinking sebelum atau saat tidur?",
     "icon": "🧠",             "detail": "Pikiran terus berputar dan sulit dihentikan"},
    {"id": "hp_sebelum_tidur", "teks": "Apakah Anda menggunakan HP/gadget dalam 1 jam sebelum tidur?",
     "icon": "📱",             "detail": "Termasuk media sosial, YouTube, game, atau chatting"},
    {"id": "lelah_bangun",     "teks": "Apakah Anda masih merasa lelah saat bangun tidur?",
     "icon": "😴",             "detail": "Merasa tidak segar meski sudah tidur cukup lama"},
    {"id": "tidur_tidak_teratur","teks": "Apakah jadwal tidur Anda tidak teratur setiap hari?",
     "icon": "📅",             "detail": "Jam tidur dan bangun yang berbeda-beda tiap hari"},
    {"id": "mendengkur",       "teks": "Apakah Anda sering mendengkur saat tidur?",
     "icon": "💤",             "detail": "Dengkuran keras yang disadari sendiri atau diberitahu orang lain"},
]


# ============================================================
# FORWARD CHAINING INFERENCE ENGINE
# ============================================================
def forward_chaining(gejala_aktif: list) -> dict:
    """
    Mesin inferensi forward chaining:
    1. Ambil semua gejala yang dijawab 'Ya' (gejala_aktif)
    2. Iterasi setiap rule dalam knowledge base
    3. Hitung berapa banyak gejala rule yang terpenuhi
    4. Pilih rule dengan skor kecocokan tertinggi
    5. Hanya diagnosa jika minimal 60% gejala terpenuhi
    """
    gejala_set = set(gejala_aktif)
    hasil_cocok = []

    for rule in rules:
        gejala_rule = set(rule["gejala"])
        irisan = gejala_set & gejala_rule          # gejala yang cocok
        skor = len(irisan) / len(gejala_rule)      # persentase kecocokan

        if skor >= 0.6:                            # threshold: 60% gejala terpenuhi
            hasil_cocok.append({
                "rule": rule,
                "skor": skor,
                "terpenuhi": list(irisan),
                "kurang": list(gejala_rule - gejala_set)
            })

    if not hasil_cocok:
        return {"diagnosa": None, "pesan": "tidak_cukup"}

    # Ambil rule dengan skor tertinggi
    terbaik = max(hasil_cocok, key=lambda x: (x["skor"], len(x["terpenuhi"])))
    return {
        "diagnosa": terbaik["rule"],
        "skor": round(terbaik["skor"] * 100),
        "gejala_terpenuhi": terbaik["terpenuhi"],
        "gejala_kurang": terbaik["kurang"],
        "pesan": "ditemukan"
    }


# ============================================================
# FLASK ROUTES
# ============================================================
@app.route("/")
def index():
    return render_template("index.html", pertanyaan=pertanyaan)


@app.route("/pertanyaan", methods=["GET"])
def get_pertanyaan():
    return jsonify({"pertanyaan": pertanyaan})


@app.route("/diagnosa", methods=["POST"])
def diagnosa():
    data = request.get_json()
    jawaban = data.get("jawaban", {})  # {"sulit_tidur": true, "cemas": false, ...}

    # Ambil gejala aktif (dijawab "Ya")
    gejala_aktif = [gejala for gejala, nilai in jawaban.items() if nilai is True]

    if len(gejala_aktif) == 0:
        return jsonify({
            "status": "tidak_ada_gejala",
            "pesan": "Anda tidak memilih gejala apapun. Silakan jawab pertanyaan dengan jujur.",
            "diagnosa": None
        })

    # Jalankan inferensi
    hasil = forward_chaining(gejala_aktif)

    if hasil["pesan"] == "tidak_cukup":
        return jsonify({
            "status": "tidak_cukup",
            "pesan": "Gejala yang Anda alami belum cukup untuk menentukan penyebab gangguan tidur secara spesifik.",
            "gejala_aktif": gejala_aktif,
            "saran_umum": [
                "Jaga jadwal tidur yang konsisten setiap hari",
                "Hindari kafein dan gadget sebelum tidur",
                "Konsultasikan ke dokter jika gangguan berlanjut lebih dari 2 minggu"
            ],
            "diagnosa": None
        })

    rule = hasil["diagnosa"]
    return jsonify({
        "status": "ditemukan",
        "gejala_aktif": gejala_aktif,
        "gejala_terpenuhi": hasil["gejala_terpenuhi"],
        "skor_kecocokan": hasil["skor"],
        "diagnosa": {
            "judul": rule["diagnosa"],
            "deskripsi": rule["deskripsi"],
            "solusi": rule["solusi"],
            "tingkat": rule["tingkat"],
            "warna": rule["warna"]
        }
    })


if __name__ == "__main__":
    app.run(debug=True, port=8080)
