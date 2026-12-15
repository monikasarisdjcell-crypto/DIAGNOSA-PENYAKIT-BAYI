"""Mesin inferensi sistem pakar diagnosa penyakit bayi.

Metode: forward chaining + Certainty Factor (CF).
Basis pengetahuan dibaca dari file CSV (gejala, penyakit, rule_base).
"""
from pathlib import Path

import pandas as pd

FOLDER = Path(__file__).parent

# Bobot keyakinan pengguna (CF user) untuk tiap pilihan jawaban
CF_USER = {"Ya": 1.0, "Ragu-ragu": 0.5, "Tidak": 0.0}

# Penyakit dengan CF >= AMBANG ditampilkan sebagai kemungkinan diagnosa
AMBANG = 0.5
# Penyakit yang selisihnya dengan hasil tertinggi kurang dari ini ikut ditampilkan
SELISIH_TIPIS = 0.10

# Pertanyaan tanda bahaya (diajukan di awal konsultasi)
PERTANYAAN_TANDA_BAHAYA = {
    "TB01": "Bayi sesak napas, napas sangat cepat, atau napasnya berbunyi",
    "TB02": "Bayi kejang",
    "TB03": "Demam sudah berlangsung lebih dari 3 hari",
    "TB04": "Bayi sangat lemas, sulit dibangunkan, atau tidak mau menyusu/minum sama sekali",
    "TB05": "Kuning muncul dalam 24 jam pertama setelah lahir",
    "TB06": "Telapak tangan dan telapak kaki ikut tampak kuning",
    "TB07": "Bayi menangis melengking atau tubuhnya melengkung kaku",
    "TB08": "Kuning bertahan lebih dari 2 minggu",
}


def muat_data():
    """Membaca basis pengetahuan dari file CSV."""
    gejala = pd.read_csv(FOLDER / "gejala.csv", dtype=str)
    penyakit = pd.read_csv(FOLDER / "penyakit.csv", dtype=str)
    rule = pd.read_csv(FOLDER / "rule_base.csv")
    return gejala, penyakit, rule


def gabung_cf(cf_lama, cf_baru):
    """Kombinasi dua CF positif: CF1 + CF2 * (1 - CF1)."""
    return cf_lama + cf_baru * (1 - cf_lama)


def hitung_cf(jawaban, rule):
    """Menghitung CF tiap penyakit.

    jawaban : dict {kode_gejala: cf_user}, mis. {"G01": 1.0, "G02": 0.5}
    rule    : DataFrame basis aturan (aturan, penyakit, gejala, cf_pakar)
    return  : dict {kode_penyakit: cf} terurut dari yang tertinggi
    """
    hasil = {}
    for kode_penyakit, aturan in rule.groupby("penyakit", sort=False):
        cf = 0.0
        for baris in aturan.itertuples():
            cf_user = jawaban.get(baris.gejala, 0.0)
            if cf_user <= 0:  # gejala dijawab "Tidak" atau belum ditanya
                continue
            cf_gejala = baris.cf_pakar * cf_user  # CF pakar x CF user
            cf = gabung_cf(cf, cf_gejala)
        hasil[kode_penyakit] = cf
    return dict(sorted(hasil.items(), key=lambda x: x[1], reverse=True))


def pilih_hasil(skor):
    """Memilih penyakit yang ditampilkan sebagai hasil diagnosa.

    Kosong jika CF tertinggi masih di bawah ambang (gejala belum cukup).
    """
    urut = [(k, v) for k, v in skor.items() if v > 0]
    if not urut or urut[0][1] < AMBANG:
        return []
    tertinggi = urut[0][1]
    return [
        (k, v) for k, v in urut if v >= AMBANG or tertinggi - v < SELISIH_TIPIS
    ]


def cek_tanda_bahaya(usia_bulan, jawaban, tb):
    """Aturan red flag. Mengembalikan list (tingkat, pesan).

    tingkat: "darurat" (segera ke IGD/fasilitas kesehatan) atau
             "periksa" (periksakan ke dokter).
    Gejala yang dijawab "Ragu-ragu" (CF >= 0.5) dianggap ada, demi keamanan.
    """

    def ada(kode):
        return jawaban.get(kode, 0.0) >= 0.5

    hasil = []
    if usia_bulan < 3 and (ada("G05") or ada("G06")):
        hasil.append(("darurat", "Demam pada bayi di bawah 3 bulan perlu segera diperiksa tenaga kesehatan."))
    if tb.get("TB01"):
        hasil.append(("darurat", "Sesak napas atau napas cepat/berbunyi pada bayi perlu penanganan segera."))
    if tb.get("TB02"):
        hasil.append(("darurat", "Kejang pada bayi adalah kondisi darurat, segera ke IGD."))
    if tb.get("TB04"):
        hasil.append(("darurat", "Bayi sangat lemas atau tidak mau menyusu/minum sama sekali perlu segera diperiksa."))
    if ada("G11") and ada("G14") and ada("G09"):
        hasil.append(("darurat", "Diare disertai tanda dehidrasi dan lemas perlu segera ditangani di fasilitas kesehatan."))
    if tb.get("TB05"):
        hasil.append(("darurat", "Kuning yang muncul dalam 24 jam pertama setelah lahir perlu segera diperiksa."))
    if tb.get("TB06"):
        hasil.append(("darurat", "Kuning sampai telapak tangan dan kaki perlu segera diperiksa."))
    if tb.get("TB07") or (ada("G31") and (ada("G05") or ada("G06"))):
        hasil.append(("darurat", "Kuning disertai demam, tangisan melengking, atau tubuh melengkung perlu segera ditangani."))
    if ada("G15"):
        hasil.append(("periksa", "Tinja berdarah atau berlendir perlu diperiksakan ke dokter."))
    if tb.get("TB08"):
        hasil.append(("periksa", "Kuning yang bertahan lebih dari 2 minggu perlu diperiksakan ke dokter."))
    if tb.get("TB03"):
        hasil.append(("periksa", "Demam lebih dari 3 hari perlu diperiksakan ke dokter."))
    if ada("G31") and ada("G34"):
        hasil.append(("periksa", "Kuning disertai tinja pucat perlu diperiksakan ke dokter."))
    return hasil
