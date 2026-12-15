"""Chatbot sistem pakar diagnosa penyakit bayi (Streamlit).

Jalankan: streamlit run app.py
"""
import pandas as pd
import streamlit as st

from inferensi import (
    CF_USER,
    PERTANYAAN_TANDA_BAHAYA,
    cek_tanda_bahaya,
    hitung_cf,
    muat_data,
    pilih_hasil,
)

st.set_page_config(
    page_title="Chatbot Pakar Penyakit Bayi",
    page_icon="👶",
    layout="centered",
)

# ---------- Tema Hijau & Styling ----------
st.markdown(
    """
    <style>
        .header-hijau {
            background: linear-gradient(135deg, #1b7a43 0%, #2ea85d 100%);
            color: #ffffff;
            padding: 16px 20px;
            border-radius: 14px;
            margin-bottom: 14px;
            box-shadow: 0 3px 10px rgba(27, 122, 67, 0.16);
        }
        .header-hijau h1 {
            color: #ffffff;
            font-size: 1.45rem;
            margin: 0 0 4px 0;
        }
        .header-hijau p {
            color: #e8f8ee;
            margin: 0;
            font-size: 0.88rem;
        }
        .info-pasien {
            background-color: #eefaf2;
            border: 1px solid #b7e4c7;
            color: #14532d;
            padding: 10px 14px;
            border-radius: 10px;
            font-size: 0.9rem;
            margin-bottom: 14px;
        }
        div.stButton > button,
        div.stFormSubmitButton > button {
            background-color: #1f8a4c;
            color: #ffffff;
            border: 1px solid #19733f;
            border-radius: 10px;
            font-weight: 500;
        }
        div.stButton > button:hover,
        div.stFormSubmitButton > button:hover {
            background-color: #166838;
            color: #ffffff;
            border-color: #166838;
        }
        [data-testid="stChatMessage"] {
            background-color: #f4fbf6;
            border: 1px solid #d8f3dc;
            border-radius: 12px;
            padding: 8px 12px;
            margin-bottom: 8px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def muat():
    return muat_data()


gejala, penyakit, rule = muat()
NAMA = dict(zip(penyakit["kode"], penyakit["nama"]))
DATA_PENYAKIT = penyakit.set_index("kode").to_dict("index")

KATEGORI = ["Pernapasan", "Pencernaan", "Kulit", "Mulut", "Kuning"]
LABEL_KATEGORI = {
    "Pernapasan": "pernapasan (batuk, pilek, bersin)",
    "Pencernaan": "pencernaan (BAB, perut, muntah)",
    "Kulit": "pada kulit (ruam, bintik, area popok)",
    "Mulut": "di mulut (bercak putih, sulit menyusu)",
    "Kuning": "kulit atau mata tampak kuning",
}

SAPAAN = (
    "Halo! Saya chatbot pakar yang membantu memberi **informasi awal** tentang "
    "penyakit umum pada bayi. Hasilnya bukan pengganti pemeriksaan dokter.\n\n"
    "Silakan isi data pasien terlebih dahulu untuk memulai konsultasi."
)


def langkah_gejala(kategori):
    return [("gejala", k) for k in gejala.loc[gejala["kategori"] == kategori, "kode"]]


def susun_antrian_penyakit(kode_penyakit):
    """Susun daftar pertanyaan gejala khusus untuk penyakit terpilih (sesuai rule_base.csv)."""
    if not kode_penyakit or kode_penyakit == "SEMUA":
        return langkah_gejala("Umum") + [("saring", k) for k in KATEGORI]

    # Kolom di rule_base.csv sesuai inferensi.py: 'penyakit' dan 'gejala'
    terkait = (
        rule.loc[rule["penyakit"] == kode_penyakit, "gejala"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )
    if not terkait:
        return langkah_gejala("Umum") + [("saring", k) for k in KATEGORI]

    urutan_kode = [k for k in gejala["kode"] if k in terkait]
    return [("gejala", k) for k in urutan_kode]


# ---------- state dan alur percakapan ----------
def reset():
    s = st.session_state
    s.pesan = [("assistant", SAPAAN)]
    s.tahap = "profil"
    s.nama_bayi = ""
    s.usia = 0
    s.kode_penyakit = None
    s.tb = {}
    s.jawaban = {}
    s.antrian = []
    s.idx = 0
    s.input_nama = ""
    s.input_usia = 0
    for kode in PERTANYAAN_TANDA_BAHAYA:
        s[f"tb_{kode}"] = False


def tambah(peran, teks):
    st.session_state.pesan.append((peran, teks))


def teks_pertanyaan(langkah):
    jenis, nilai = langkah
    if jenis == "gejala":
        dasar = gejala.loc[gejala["kode"] == nilai, "pertanyaan"].iloc[0]
        if st.session_state.kode_penyakit and st.session_state.kode_penyakit != "SEMUA":
            nama_p = NAMA.get(st.session_state.kode_penyakit, "")
            return f"**[{nama_p}]** {dasar}"
        return dasar
    return f"Apakah bayi memiliki keluhan {LABEL_KATEGORI[nilai]}?"


def kirim_profil():
    s = st.session_state
    s.nama_bayi = s.input_nama.strip() or "Bayi"
    s.usia = int(s.input_usia)
    usia_teks = "di bawah 1 bulan" if s.usia == 0 else f"{s.usia} bulan"
    tambah("user", f"Nama Pasien: **{s.nama_bayi}** | Usia: **{usia_teks}**")
    tambah("assistant", "Silakan pilih penyakit atau keluhan utama yang ingin dikonsultasikan:")
    s.tahap = "pilih_penyakit"


def pilih_penyakit(kode):
    s = st.session_state
    s.kode_penyakit = kode
    s.jawaban = {}
    label = "Semua Kemungkinan Penyakit" if kode == "SEMUA" else NAMA[kode]
    tambah("user", f"Pilih Konsultasi: **{label}**")
    tambah(
        "assistant",
        "Sebelum menjawab pertanyaan gejala, apakah bayi mengalami salah satu **tanda bahaya** berikut? "
        "Centang jika ada, atau langsung tekan **Lanjut**.",
    )
    s.tahap = "tb"


def kirim_tb():
    s = st.session_state
    s.tb = {k: bool(s.get(f"tb_{k}", False)) for k in PERTANYAAN_TANDA_BAHAYA}
    dipilih = [PERTANYAAN_TANDA_BAHAYA[k] for k, v in s.tb.items() if v]
    tambah("user", "Tanda bahaya: " + ("; ".join(dipilih) if dipilih else "tidak ada"))

    darurat = [p for t, p in cek_tanda_bahaya(s.usia, {}, s.tb) if t == "darurat"]
    if darurat:
        tambah(
            "assistant",
            "**Peringatan Darurat:** kondisi yang Anda centang termasuk tanda bahaya. "
            "Sebaiknya segera bawa bayi ke fasilitas kesehatan atau IGD tanpa menunggu hasil chatbot ini.",
        )

    tambah("assistant", "Jawab pertanyaan gejala berikut sesuai kondisi bayi saat ini:")
    s.antrian = susun_antrian_penyakit(s.kode_penyakit)
    s.idx = 0
    s.tahap = "tanya"
    tanya_berikutnya()


def tanya_berikutnya():
    s = st.session_state
    if s.idx >= len(s.antrian):
        selesai()
    else:
        tambah("assistant", teks_pertanyaan(s.antrian[s.idx]))


def jawab(pilihan):
    s = st.session_state
    jenis, nilai = s.antrian[s.idx]
    tambah("user", pilihan)
    if jenis == "gejala":
        s.jawaban[nilai] = CF_USER.get(pilihan, 0.0)
    elif pilihan == "Ya":
        s.antrian[s.idx + 1 : s.idx + 1] = langkah_gejala(nilai)
    s.idx += 1
    tanya_berikutnya()


def selesai():
    s = st.session_state
    skor = hitung_cf(s.jawaban, rule)
    terpilih = pilih_hasil(skor)
    peringatan = cek_tanda_bahaya(s.usia, s.jawaban, s.tb)
    s.skor = skor
    tambah("assistant", susun_laporan(terpilih, peringatan))
    tambah("assistant", "Apakah Anda ingin melakukan konsultasi untuk penyakit atau keluhan lain?")
    s.tahap = "hasil"


def susun_laporan(terpilih, peringatan):
    bagian = []
    if peringatan:
        baris = ["**Tanda bahaya yang terdeteksi:**"]
        for tingkat, pesan in peringatan:
            awal = "Segera ke fasilitas kesehatan/IGD" if tingkat == "darurat" else "Periksakan ke dokter"
            baris.append(f"- {pesan} ({awal})")
        bagian.append("\n".join(baris))

    if not terpilih:
        bagian.append(
            "**Hasil Analisa:** Gejala yang Anda pilih belum cukup untuk menyimpulkan penyakit tertentu "
            "(nilai keyakinan di bawah 50%). Jika bayi tampak tidak sehat, sebaiknya konsultasikan ke dokter."
        )
    else:
        kode, cf = terpilih[0]
        baris = [f"**Kemungkinan Terbesar: {NAMA[kode]} ({cf * 100:.1f}%)**"]
        if len(terpilih) > 1:
            lain = ", ".join(f"{NAMA[k]} ({v * 100:.1f}%)" for k, v in terpilih[1:])
            baris.append(f"Kemungkinan lain: {lain}.")
        baris.append(f"\n{DATA_PENYAKIT[kode]['deskripsi']}")
        baris.append(f"\n**Saran penanganan awal:** {DATA_PENYAKIT[kode]['saran']}")
        bagian.append("\n".join(baris))

    bagian.append(
        "_Hasil ini hanya informasi awal berdasarkan sistem pakar dan bukan pengganti "
        "pemeriksaan dokter. Jika kondisi bayi memburuk atau Anda ragu, segera ke fasilitas kesehatan._"
    )
    return "\n\n".join(bagian)


def lanjut_konsultasi_lain():
    s = st.session_state
    s.jawaban = {}
    s.antrian = []
    s.idx = 0
    s.kode_penyakit = None
    tambah("user", "Ya, lanjut")
    tambah("assistant", "Silakan pilih penyakit lain yang ingin dikonsultasikan:")
    s.tahap = "pilih_penyakit"


if "tahap" not in st.session_state:
    reset()
s = st.session_state

# ---------- Tampilan Antarmuka ----------
st.markdown(
    """
    <div class="header-hijau">
        <h1>👶 Konsultasi Pakar Penyakit Bayi</h1>
        <p>Sistem Pakar Diagnosis Awal dengan Metode Forward Chaining & Certainty Factor</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if s.tahap != "profil":
    usia_info = "di bawah 1 bulan" if s.usia == 0 else f"{s.usia} bulan"
    topik_info = (
        NAMA[s.kode_penyakit]
        if s.kode_penyakit and s.kode_penyakit != "SEMUA"
        else "Semua Penyakit"
    )
    st.markdown(
        f'<div class="info-pasien">🌿 <b>Pasien:</b> {s.nama_bayi} &nbsp;|&nbsp; '
        f'<b>Usia:</b> {usia_info} &nbsp;|&nbsp; <b>Konsultasi:</b> {topik_info}</div>',
        unsafe_allow_html=True,
    )
