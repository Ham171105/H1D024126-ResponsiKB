from flask import Flask, render_template, request, jsonify
import numpy as np

app = Flask(__name__)

# ============================================================
# FUNGSI KEANGGOTAAN (Membership Functions)
# ============================================================

def trimf(x, a, b, c):
    """Fungsi keanggotaan SEGITIGA (triangular)"""
    if x <= a or x >= c:
        return 0.0
    elif a < x <= b:
        return (x - a) / (b - a)
    else:
        return (c - x) / (c - b)

def trapmf(x, a, b, c, d):
    """Fungsi keanggotaan TRAPESIUM"""
    if x <= a or x >= d:
        return 0.0
    elif a < x <= b:
        return (x - a) / (b - a)
    elif b < x <= c:
        return 1.0
    else:
        return (d - x) / (d - c)

# ============================================================
# DEFINISI HIMPUNAN FUZZY PER VARIABEL INPUT
# Skala: 0–10
# ============================================================

MEMBERSHIP = {
    # Variabel 1: Frekuensi makan per hari (ideal = 3x/hari → 6/10)
    "frekuensi_makan": {
        "rendah":  lambda x: trapmf(x, 0, 0, 2, 4),
        "sedang":  lambda x: trimf(x,  2, 5, 8),
        "tinggi":  lambda x: trapmf(x, 6, 8, 10, 10),
    },
    # Variabel 2: Konsumsi sayur dan buah (semakin tinggi semakin baik)
    "sayur_buah": {
        "rendah":  lambda x: trapmf(x, 0, 0, 2, 5),
        "sedang":  lambda x: trimf(x,  3, 5, 7),
        "tinggi":  lambda x: trapmf(x, 5, 8, 10, 10),
    },
    # Variabel 3: Konsumsi fast food (semakin tinggi semakin buruk)
    "fast_food": {
        "rendah":  lambda x: trapmf(x, 0, 0, 2, 5),
        "sedang":  lambda x: trimf(x,  3, 5, 7),
        "tinggi":  lambda x: trapmf(x, 5, 8, 10, 10),
    },
    # Variabel 4: Konsumsi air putih (semakin tinggi semakin baik)
    "air_putih": {
        "rendah":  lambda x: trapmf(x, 0, 0, 3, 5),
        "sedang":  lambda x: trimf(x,  3, 5, 7),
        "tinggi":  lambda x: trapmf(x, 5, 8, 10, 10),
    },
    # Variabel 5: Konsumsi minuman manis (semakin tinggi semakin buruk)
    "minuman_manis": {
        "rendah":  lambda x: trapmf(x, 0, 0, 2, 5),
        "sedang":  lambda x: trimf(x,  3, 5, 7),
        "tinggi":  lambda x: trapmf(x, 5, 8, 10, 10),
    },
}

# ============================================================
# RULE FUZZY (Mamdani)
# Format: { "conditions": {var: himpunan}, "output": himpunan_output }
# AND = MIN, Agregasi = MAX
# ============================================================

RULES = [
    # === KATEGORI SEHAT ===
    {
        "conditions": {"sayur_buah": "tinggi", "air_putih": "tinggi", "fast_food": "rendah"},
        "output": "sehat"
    },
    {
        "conditions": {"sayur_buah": "tinggi", "minuman_manis": "rendah", "frekuensi_makan": "sedang"},
        "output": "sehat"
    },
    {
        "conditions": {"frekuensi_makan": "tinggi", "air_putih": "tinggi", "fast_food": "rendah"},
        "output": "sehat"
    },
    {
        "conditions": {"sayur_buah": "tinggi", "air_putih": "tinggi", "minuman_manis": "rendah"},
        "output": "sehat"
    },

    # === KATEGORI CUKUP ===
    {
        "conditions": {"sayur_buah": "sedang", "fast_food": "sedang", "air_putih": "sedang"},
        "output": "cukup"
    },
    {
        "conditions": {"frekuensi_makan": "sedang", "sayur_buah": "sedang", "minuman_manis": "sedang"},
        "output": "cukup"
    },
    {
        "conditions": {"sayur_buah": "tinggi", "fast_food": "sedang"},
        "output": "cukup"
    },
    {
        "conditions": {"air_putih": "sedang", "minuman_manis": "sedang", "fast_food": "rendah"},
        "output": "cukup"
    },

    # === KATEGORI TIDAK SEHAT ===
    {
        "conditions": {"sayur_buah": "rendah", "fast_food": "tinggi"},
        "output": "tidak_sehat"
    },
    {
        "conditions": {"minuman_manis": "tinggi", "air_putih": "rendah"},
        "output": "tidak_sehat"
    },
    {
        "conditions": {"fast_food": "tinggi", "minuman_manis": "tinggi"},
        "output": "tidak_sehat"
    },
    {
        "conditions": {"sayur_buah": "rendah", "air_putih": "rendah", "frekuensi_makan": "rendah"},
        "output": "tidak_sehat"
    },
    {
        "conditions": {"fast_food": "tinggi", "sayur_buah": "rendah", "minuman_manis": "tinggi"},
        "output": "tidak_sehat"
    },
]

# ============================================================
# FUNGSI KEANGGOTAAN OUTPUT (Kualitas Pola Makan: 0–100)
# ============================================================

def output_mf(z, category):
    """Fungsi keanggotaan output untuk defuzzifikasi centroid"""
    if category == "tidak_sehat":
        return trapmf(z, 0, 0, 20, 40)
    elif category == "cukup":
        return trimf(z, 25, 50, 75)
    elif category == "sehat":
        return trapmf(z, 60, 80, 100, 100)
    return 0.0

# ============================================================
# PROSES FUZZY MAMDANI
# ============================================================

def fuzzifikasi(inputs):
    """
    Step 1: Fuzzifikasi
    Mengubah nilai crisp input → derajat keanggotaan (0–1)
    """
    fuzz = {}
    for var, himpunans in MEMBERSHIP.items():
        fuzz[var] = {}
        val = inputs.get(var, 0)
        for nama_himpunan, mf_func in himpunans.items():
            fuzz[var][nama_himpunan] = round(mf_func(val), 4)
    return fuzz

def inferensi(fuzz_values):
    """
    Step 2: Inferensi Mamdani
    - Operator AND = MIN
    - Agregasi output = MAX per kategori
    """
    aggregated = {"sehat": 0.0, "cukup": 0.0, "tidak_sehat": 0.0}
    fired_rules = []

    for i, rule in enumerate(RULES):
        # Hitung derajat aktivasi rule (AND = MIN)
        degrees = []
        for var, himpunan in rule["conditions"].items():
            deg = fuzz_values.get(var, {}).get(himpunan, 0.0)
            degrees.append(deg)

        fire_strength = min(degrees)  # AND = MIN

        # Agregasi (MAX)
        output_cat = rule["output"]
        if fire_strength > aggregated[output_cat]:
            aggregated[output_cat] = fire_strength

        fired_rules.append({
            "rule_id": i + 1,
            "conditions": rule["conditions"],
            "output": output_cat,
            "strength": round(fire_strength, 4)
        })

    return aggregated, fired_rules

def defuzzifikasi(aggregated):
    """
    Step 3: Defuzzifikasi - Metode Centroid
    z* = Σ(z × μ(z)) / Σμ(z)
    """
    z_range = np.linspace(0, 100, 500)
    numerator = 0.0
    denominator = 0.0

    for z in z_range:
        # Gabungkan semua output yang teragregasi (clipping)
        mu_total = 0.0
        for cat, alpha in aggregated.items():
            mu = min(alpha, output_mf(z, cat))  # clipping
            if mu > mu_total:
                mu_total = mu  # MAX agregasi

        numerator += z * mu_total
        denominator += mu_total

    if denominator == 0:
        return 0.0

    return round(numerator / denominator, 2)

def get_category(crisp_value):
    """Tentukan kategori dari nilai crisp hasil defuzzifikasi"""
    if crisp_value < 35:
        return "Tidak Sehat"
    elif crisp_value < 65:
        return "Cukup"
    else:
        return "Sehat"

def get_saran(category, inputs):
    """Saran berdasarkan kategori dan input"""
    SARAN = {
        "Tidak Sehat": [
            "Segera kurangi konsumsi makanan cepat saji secara drastis",
            "Mulai konsumsi sayur dan buah minimal 3 porsi per hari",
            "Ganti minuman manis dengan air putih minimal 8 gelas/hari",
            "Atur jadwal makan teratur: pagi, siang, dan malam",
            "Konsultasikan dengan ahli gizi untuk program perbaikan pola makan"
        ],
        "Cukup": [
            "Tingkatkan konsumsi sayur dan buah menjadi 5 porsi per hari",
            "Kurangi frekuensi konsumsi minuman manis",
            "Pastikan minum air putih minimal 8 gelas setiap hari",
            "Pertahankan jadwal makan yang teratur",
            "Kurangi sedikit konsumsi makanan cepat saji"
        ],
        "Sehat": [
            "Pertahankan pola makan sehat yang sudah berjalan dengan baik",
            "Variasikan sumber sayur dan buah setiap minggu",
            "Jaga konsistensi jadwal makan dan asupan air putih",
            "Tetap batasi konsumsi makanan cepat saji dan minuman manis",
            "Jadikan kebiasaan sehat ini sebagai gaya hidup jangka panjang"
        ]
    }
    return SARAN.get(category, [])

# ============================================================
# ROUTES
# ============================================================

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/proses", methods=["POST"])
def proses():
    data = request.get_json()

    # Ambil input dari user
    inputs = {
        "frekuensi_makan": float(data.get("frekuensi_makan", 5)),
        "sayur_buah":      float(data.get("sayur_buah", 5)),
        "fast_food":       float(data.get("fast_food", 5)),
        "air_putih":       float(data.get("air_putih", 5)),
        "minuman_manis":   float(data.get("minuman_manis", 5)),
    }

    # Step 1: Fuzzifikasi
    fuzz_values = fuzzifikasi(inputs)

    # Step 2: Inferensi Mamdani
    aggregated, fired_rules = inferensi(fuzz_values)

    # Step 3: Defuzzifikasi Centroid
    crisp_value = defuzzifikasi(aggregated)

    # Kategori & Saran
    category = get_category(crisp_value)
    saran = get_saran(category, inputs)

    return jsonify({
        "inputs": inputs,
        "fuzzifikasi": fuzz_values,
        "agregasi": {k: round(v, 4) for k, v in aggregated.items()},
        "fired_rules": [r for r in fired_rules if r["strength"] > 0],
        "crisp_value": crisp_value,
        "kategori": category,
        "saran": saran
    })

if __name__ == "__main__":
    app.run(debug=True, port=5001)