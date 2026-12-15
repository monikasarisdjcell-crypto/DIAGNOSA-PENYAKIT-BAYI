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

st.markdown(
    """
    <style>
        .header-hijau {
            background: linear-gradient(135deg, #166534 0%, #22c55e 100%);
            color: #ffffff;
            padding: 16px 18px;
            border-radius: 14px;
            margin-bottom: 14px;
            box-shadow: 0 4px 12px rgba(22, 101, 52, 0.18);
        }
        .header-hijau h1 {
            color: #ffffff !important;
            font-size: 1.35rem;
            line-height: 1.3;
            margin: 0 0 6px 0;
        }
        .header-hijau p {
            color: #dcfce7 !important;
            margin: 0;
            font-size: 0.86rem;
            line-height: 1.4;
        }
        .info-pasien {
            background-color: #dcfce7;
            border: 1px solid #4ade80;
            color: #052e16 !important;
            padding: 10px 14px;
            border-radius: 10px;
            font-size: 0.88rem;
            margin-bottom: 14px;
        }
        .kartu-pertanyaan {
            background-color: #f0fdf4;
            border: 1px solid #86efac;
            border-radius: 12px;
            padding: 14px 16px;
            margin-top: 8px;
            margin-bottom: 10px;
            color: #052e16 !important;
        }
        .header-pertanyaan {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            margin-bottom: 6px;
            font-weight: 700;
            color: #166534 !important;
        }
        .badge-pertanyaan {
            background-color: #dcfce7;
            border: 1px solid #4ade80;
            color: #14532d !important;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        div.stButton > button,
        div.stFormSubmitButton > button {
            background-color: #15803d;
            color: #ffffff !important;
            border: 1px solid #166534;
            border-radius: 10px;
            font-weight: 600;
            min-height: 44px;
        }
        div.stButton > button:hover,
        div.stFormSubmitButton > button:hover {
            background-color: #166534;
            color: #ffffff !important;
            border-color: #14532d;
        }
        [data-testid="stChatMessage"] {
            background-color: #ecfdf5 !important;
            border: 1px solid #86efac !important;
            border-radius: 12px;
            padding: 10px 12px;
            margin-bottom: 8px;
        }
        [data-testid="stChatMessage"] p,
        [data-testid="stChatMessage"] li,
        [data-testid="stChatMessage"] span,
        [data-testid="stChatMessage"] strong,
        [data-testid="stChatMessage"] em,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
            color: #0f172a !important;
            font-size: 0.95rem;
            line-height: 1.5;
        }
        @media (max-width: 600px) {
            .header-hijau h1 {
                font-size: 1.2rem;
            }
            .header-hijau p {
                font-size: 0.82rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Data Cadangan Sesuai Dokumen ----------
PENYAKIT_BAWAAN = {
    "P01": {
        "nama": "Batuk pilek (ISPA ringan)",
        "deskripsi": "Infeksi saluran pernapasan atas ringan yang umumnya ditandai hidung tersumbat/berair, bersin, batuk, atau demam ringan.",
        "saran": "Pastikan bayi cukup cairan/ASI, bersihkan lendir hidung dengan lembut, jaga udara tetap nyaman, dan pantau napas serta suhu tubuh.",
    },
    "P02": {
        "nama": "Demam",
        "deskripsi": "Peningkatan suhu tubuh (umumnya ≥ 38°C) sebagai respons tubuh terhadap infeksi atau kondisi tertentu.",
        "saran": "Pakaikan baju tipis yang menyerap keringat, beri ASI/cairan lebih sering untuk mencegah dehidrasi, dan kompres hangat bila perlu.",
    },
    "P03": {
        "nama": "Diare",
        "deskripsi": "Buang air besar cair dengan frekuensi 3 kali atau lebih dalam sehari, dapat disertai perut mulas/kembung, mual/muntah, atau tanda dehidrasi.",
        "saran": "Utamakan pencegahan dehidrasi dengan pemberian ASI atau cairan rehidrasi sesuai anjuran tenaga kesehatan, dan perhatikan frekuensi pipis.",
    },
    "P04": {
        "nama": "Ruam popok",
        "deskripsi": "Iritasi atau peradangan kulit di area tertutup popok (bokong, selangkangan, lipatan paha) yang tampak merah, bintik merah, atau lecet.",
        "saran": "Ganti popok lebih sering, bersihkan area popok dengan lembut, angin-anginkan kulit sebelum memakai popok baru, dan gunakan krim pelindung.",
    },
    "P05": {
        "nama": "Biang keringat",
        "deskripsi": "Bintik merah kecil atau lenting kecil berisi cairan bening akibat sumbatan saluran keringat di area hangat/tertutup.",
        "saran": "Pindahkan bayi ke ruangan yang sejuk dan berventilasi baik, gunakan pakaian longgar berbahan katun, serta hindari menggaruk area ruam.",
    },
    "P06": {
        "nama": "Sembelit",
        "deskripsi": "BAB lebih jarang (kurang dari 3 kali per minggu) dengan tinja keras/kering atau bayi tampak mengejan kesakitan saat BAB.",
        "saran": "Perhatikan asupan cairan/ASI (atau MPASI berserat bila bayi sudah usia MPASI) dan lakukan gerakan lembut seperti menggerakkan kaki bayi.",
    },
    "P07": {
        "nama": "Sariawan jamur (oral thrush)",
        "deskripsi": "Infeksi jamur di mulut yang ditandai bercak putih seperti keju/susu di lidah, pipi bagian dalam, gusi, atau langit-langit yang tidak mudah hilang saat diusap.",
        "saran": "Jaga kebersihan dot/mainan/perlengkapan bayi, periksa kenyamanan menyusu, dan konsultasikan ke dokter untuk obat antijamur yang aman.",
    },
    "P08": {
        "nama": "Bayi kuning (ikterus neonatorum)",
        "deskripsi": "Warna kekuningan pada kulit dan bagian putih mata bayi akibat peningkatan kadar bilirubin, sering mulai dari wajah lalu menjalar ke tubuh.",
        "saran": "Susui bayi lebih sering (8–12 kali sehari atau sesuai kebutuhan) dan segera periksakan ke fasilitas kesehatan untuk evaluasi kadar bilirubin.",
    },
}

GEJALA_BAWAAN = {
    "G01": "Apakah bayi mengalami hidung tersumbat atau berair?",
    "G02": "Apakah bayi sering bersin-bersin?",
    "G03": "Apakah bayi mengalami batuk (kering atau berdahak)?",
    "G04": "Apakah tampak tanda tenggorokan gatal/nyeri atau suara serak?",
    "G05": "Apakah bayi mengalami demam ringan (37,5–37,9°C)?",
    "G06": "Apakah suhu tubuh bayi ≥ 38°C?",
    "G07": "Apakah bayi tampak menggigil atau berkeringat?",
    "G08": "Apakah bayi tampak lebih rewel dari biasanya?",
    "G09": "Apakah bayi tampak lemas?",
    "G10": "Apakah nafsu makan atau minum/menyusu bayi menurun?",
    "G11": "Apakah bayi mengalami BAB cair 3 kali atau lebih per hari?",
    "G12": "Apakah perut bayi tampak mulas atau kembung?",
    "G13": "Apakah bayi mengalami mual atau muntah?",
    "G14": "Apakah ada tanda dehidrasi (mulut kering, jarang pipis, mata/ubun-ubun cekung)?",
    "G15": "Apakah terdapat lendir atau darah pada tinja bayi?",
    "G16": "Apakah kulit di area popok tampak merah?",
    "G17": "Apakah ada bintik merah atau lecet di area popok?",
    "G18": "Apakah bayi menangis atau tampak perih saat popok diganti?",
    "G19": "Apakah terlihat ruam merah terang dengan bintik-bintik di sekitarnya (satelit)?",
    "G20": "Apakah muncul bintik atau lenting kecil berisi cairan bening?",
    "G21": "Apakah area tersebut tampak gatal atau bayi sering menggaruk/menggosok?",
    "G22": "Apakah keluhan muncul di area berkeringat atau tertutup (leher, dada, punggung, lipatan)?",
    "G23": "Apakah bayi BAB jarang (kurang dari 3 kali per minggu)?",
    "G24": "Apakah tinja bayi keras, kering, dan bulat-bulat?",
    "G25": "Apakah bayi mengejan kuat atau menangis saat BAB?",
    "G26": "Apakah terlihat bercak darah segar pada tinja?",
    "G27": "Apakah ada bercak putih seperti keju pada lidah, pipi bagian dalam, gusi, atau langit-langit?",
    "G28": "Apakah bercak putih tersebut tidak hilang saat diusap?",
    "G29": "Apakah bayi enggan menyusu atau menyusu sambil menangis?",
    "G30": "Apakah sudut bibir bayi tampak pecah-pecah?",
    "G31": "Apakah kulit dan bagian putih mata bayi tampak kuning?",
    "G32": "Apakah kuning tampak menjalar dari wajah ke dada, perut, atau kaki?",
    "G33": "Apakah urine bayi berwarna pekat?",
    "G34": "Apakah tinja bayi tampak pucat atau seperti dempul?",
    "G35": "Apakah bayi tampak mengantuk berlebihan atau malas menyusu?",
}

RULE_BAWAAN = [
    ("R01", "P01", "G01", 0.8), ("R01", "P01", "G02", 0.6), ("R01", "P01", "G03", 0.8),
    ("R01", "P01", "G04", 0.6), ("R01", "P01", "G05", 0.4), ("R01", "P01", "G08", 0.3),
    ("R01", "P01", "G10", 0.3),
    ("R02", "P02", "G06", 0.9), ("R02", "P02", "G07", 0.6), ("R02", "P02", "G08", 0.4),
    ("R02", "P02", "G09", 0.5), ("R02", "P02", "G10", 0.4), ("R02", "P02", "G14", 0.3),
    ("R03", "P03", "G11", 1.0), ("R03", "P03", "G12", 0.6), ("R03", "P03", "G13", 0.6),
    ("R03", "P03", "G06", 0.3), ("R03", "P03", "G09", 0.4), ("R03", "P03", "G14", 0.7),
    ("R03", "P03", "G15", 0.5),
    ("R04", "P04", "G16", 0.9), ("R04", "P04", "G17", 0.7), ("R04", "P04", "G18", 0.8),
    ("R04", "P04", "G19", 0.6), ("R04", "P04", "G08", 0.4),
    ("R05", "P05", "G20", 0.9), ("R05", "P05", "G21", 0.7), ("R05", "P05", "G22", 0.8),
    ("R05", "P05", "G08", 0.3),
    ("R06", "P06", "G23", 0.9), ("R06", "P06", "G24", 0.9), ("R06", "P06", "G25", 0.8),
    ("R06", "P06", "G26", 0.5), ("R06", "P06", "G12", 0.5), ("R06", "P06", "G10", 0.3),
    ("R06", "P06", "G08", 0.3),
    ("R07", "P07", "G27", 1.0), ("R07", "P07", "G28", 0.8), ("R07", "P07", "G29", 0.8),
    ("R07", "P07", "G30", 0.4), ("R07", "P07", "G08", 0.3),
    ("R08", "P08", "G31", 1.0), ("R08", "P08", "G32", 0.8), ("R08", "P08", "G33", 0.5),
    ("R08", "P08", "G34", 0.5), ("R08", "P08", "G35", 0.6),
]

# Tanda bahaya yang relevan dengan penyakit terpilih
TB_PER_PENYAKIT = {
    "P01": ["TB01", "TB02", "TB04"],
    "P02": ["TB02", "TB03", "TB04"],
    "P03": ["TB02", "TB04"],
    "P04": ["TB02", "TB04"],
    "P05": ["TB02", "TB04"],
    "P06": ["TB02", "TB04"],
    "P07": ["TB04"],
    "P08": ["TB04", "TB05", "TB06", "TB07", "TB08"],
}


@st.cache_data
def muat():
    """Muat CSV jika tersedia dan valid; jika kosong/beda kolom, gunakan data bawaan."""
    nama_map = {k: v["nama"] for k, v in PENYAKIT_BAWAAN.items()}
    deskripsi_map = {k: v["deskripsi"] for k, v in PENYAKIT_BAWAAN.items()}
    saran_map = {k: v["saran"] for k, v in PENYAKIT_BAWAAN.items()}
    tanya_map = dict(GEJALA_BAWAAN)

    try:
        g_df, p_df, r_df = muat_data()
    except Exception:
        g_df = pd.DataFrame(
            [{"kode": k, "pertanyaan": t} for k, t in GEJALA_BAWAAN.items()]
        )
        p_df = pd.DataFrame(
            [
                {
                    "kode": k,
                    "nama": v["nama"],
                    "deskripsi": v["deskripsi"],
                    "saran": v["saran"],
                }
                for k, v in PENYAKIT_BAWAAN.items()
            ]
        )
        r_df = pd.DataFrame(
            RULE_BAWAAN, columns=["aturan", "penyakit", "gejala", "cf_pakar"]
        )
        return g_df, p_df, r_df, nama_map, deskripsi_map, saran_map, tanya_map

    if not p_df.empty and "kode" in p_df.columns:
        for row in p_df.itertuples():
            kode = str(getattr(row, "kode", "")).strip()
            if not kode:
                continue
            if hasattr(row, "nama") and pd.notna(row.nama) and str(row.nama).strip():
                nama_map[kode] = str(row.nama).strip()
            if hasattr(row, "deskripsi") and pd.notna(row.deskripsi) and str(row.deskripsi).strip():
                deskripsi_map[kode] = str(row.deskripsi).strip()
            if hasattr(row, "saran") and pd.notna(row.saran) and str(row.saran).strip():
                saran_map[kode] = str(row.saran).strip()

    if not g_df.empty and "kode" in g_df.columns:
        for row in g_df.itertuples():
            kode = str(getattr(row, "kode", "")).strip()
            if not kode:
                continue
            teks = None
            for col in ("pertanyaan", "gejala", "nama"):
                if hasattr(row, col) and pd.notna(getattr(row, col)) and str(getattr(row, col)).strip():
                    teks = str(getattr(row, col)).strip()
                    break
            if teks:
                if not teks.lower().startswith("apakah"):
                    teks = f"Apakah bayi mengalami {teks[0].lower() + teks[1:]}?"
                tanya_map[kode] = teks

    if r_df.empty or not {"penyakit", "gejala", "cf_pakar"}.issubset(r_df.columns):
        r_df = pd.DataFrame(
            RULE_BAWAAN, columns=["aturan", "penyakit", "gejala", "cf_pakar"]
        )
    else:
        r_df = r_df.copy()
        r_df["penyakit"] = r_df["penyakit"].astype(str).str.strip()
        r_df["gejala"] = r_df["gejala"].astype(str).str.strip()
        r_df["cf_pakar"] = pd.to_numeric(r_df["cf_pakar"], errors="coerce").fillna(0.0)

    return g_df, p_df, r_df, nama_map, deskripsi_map, saran_map, tanya_map


gejala, penyakit, rule, NAMA, DESKRIPSI, SARAN, TANYA_GEJALA = muat()
URUTAN_PENYAKIT = list(PENYAKIT_BAWAAN.keys())
if not penyakit.empty and "kode" in penyakit.columns:
    dari_csv = [str(k).strip() for k in penyakit["kode"].dropna() if str(k).strip() in NAMA]
    if dari_csv:
        URUTAN_PENYAKIT = dari_csv

SAPAAN = (
    "Halo! Saya chatbot pakar yang membantu memberikan **informasi awal** tentang "
    "penyakit umum pada bayi menggunakan metode **Certainty Factor**. "
    "Hasil konsultasi bukan pengganti pemeriksaan dokter."
)


def format_usia(nilai):
    """Ubah float usia ke format tampilan Indonesia (misal 1.5 -> '1,5 bulan')."""
    if nilai == 0:
        return "di bawah 1 bulan"
    angka = f"{nilai:g}".replace(".", ",")
    return f"{angka} bulan"


def daftar_tb_aktif(kode_penyakit):
    """Kembalikan dict {kode_tb: teks} sesuai penyakit terpilih."""
    if not kode_penyakit or kode_penyakit == "SEMUA":
        return PERTANYAAN_TANDA_BAHAYA
    kode_terpilih = TB_PER_PENYAKIT.get(kode_penyakit, list(PERTANYAAN_TANDA_BAHAYA.keys()))
    return {k: PERTANYAAN_TANDA_BAHAYA[k] for k in kode_terpilih if k in PERTANYAAN_TANDA_BAHAYA}


def susun_antrian_penyakit(kode_penyakit):
    """Ambil daftar kode gejala sesuai penyakit yang dipilih pada rule base."""
    if kode_penyakit == "SEMUA":
        terkait = rule["gejala"].dropna().unique().tolist()
    else:
        terkait = rule.loc[rule["penyakit"] == kode_penyakit, "gejala"].dropna().unique().tolist()

    urutan_valid = [k for k in TANYA_GEJALA.keys() if k in terkait]
    return urutan_valid if urutan_valid else list(TANYA_GEJALA.keys())[:5]


# ---------- State & Alur ----------
def reset():
    s = st.session_state
    s.pesan = [("assistant", SAPAAN)]
    s.tahap = "profil"
    s.nama_pasien = ""
    s.usia = 0.0
    s.kode_penyakit = None
    s.tb = {}
    s.jawaban = {}
    s.antrian = []
    s.idx = 0
    s.skor = {}
    s.input_nama = ""
    s.input_usia = "0"
    for kode in PERTANYAAN_TANDA_BAHAYA:
        s[f"tb_{kode}"] = False


def keluar_konsultasi():
    """Keluar dari sesi konsultasi aktif dan kembali ke halaman awal."""
    reset()


def tambah(peran, teks):
    st.session_state.pesan.append((peran, teks))


def kirim_profil():
    s = st.session_state
    teks_input = str(s.input_usia).strip().replace(",", ".")
    try:
        nilai_usia = float(teks_input)
        if nilai_usia < 0 or nilai_usia > 24:
            st.error("Masukkan usia bayi antara 0 sampai 24 bulan (contoh: 1,5 atau 2.5).")
            return
    except ValueError:
        st.error("Format usia tidak valid. Masukkan angka seperti 0, 1.5, atau 2,5.")
        return

    s.nama_pasien = s.input_nama.strip() or "Bayi"
    s.usia = nilai_usia
    usia_teks = format_usia(s.usia)
    tambah("user", f"Nama: **{s.nama_pasien}** | Usia: **{usia_teks}**")
    tambah("assistant", "Silakan pilih penyakit yang ingin dikonsultasikan:")
    s.tahap = "pilih_penyakit"


def pilih_penyakit(kode):
    s = st.session_state
    s.kode_penyakit = kode
    s.jawaban = {}
    for k in PERTANYAAN_TANDA_BAHAYA:
        s[f"tb_{k}"] = False
    label = "Semua Penyakit" if kode == "SEMUA" else NAMA[kode]
    tambah("user", f"Pilih Penyakit: **{label}**")
    tambah(
        "assistant",
        f"Sebelum mulai tanya gejala untuk **{label}**, centang **tanda bahaya** jika ada pada bayi, "
        "atau langsung tekan **Lanjut**.",
    )
    s.tahap = "tb"


def kirim_tb():
    s = st.session_state
    tb_aktif = daftar_tb_aktif(s.kode_penyakit)
    s.tb = {k: bool(s.get(f"tb_{k}", False)) for k in tb_aktif}
    dipilih = [tb_aktif[k] for k, v in s.tb.items() if v]
    tambah("user", "Tanda bahaya: " + ("; ".join(dipilih) if dipilih else "tidak ada"))

    darurat = [p for t, p in cek_tanda_bahaya(s.usia, {}, s.tb) if t == "darurat"]
    if darurat:
        tambah(
            "assistant",
            "**Peringatan Darurat:** kondisi yang dicentang termasuk tanda bahaya. "
            "Sebaiknya segera bawa bayi ke fasilitas kesehatan atau IGD.",
        )

    s.antrian = susun_antrian_penyakit(s.kode_penyakit)
    s.idx = 0
    s.tahap = "tanya"
    kode_g = s.antrian[0]
    prefix = "" if s.kode_penyakit == "SEMUA" else f"**[{NAMA[s.kode_penyakit]}]** "
    tambah("assistant", f"{prefix}{TANYA_GEJALA[kode_g]}")


def jawab(pilihan):
    s = st.session_state
    kode_g = s.antrian[s.idx]
    tambah("user", pilihan)
    s.jawaban[kode_g] = CF_USER.get(pilihan, 0.0)
    s.idx += 1

    if s.idx >= len(s.antrian):
        selesai()
    else:
        berikutnya = s.antrian[s.idx]
        prefix = "" if s.kode_penyakit == "SEMUA" else f"**[{NAMA[s.kode_penyakit]}]** "
        tambah("assistant", f"{prefix}{TANYA_GEJALA[berikutnya]}")


def selesai():
    s = st.session_state
    skor = hitung_cf(s.jawaban, rule)
    terpilih = pilih_hasil(skor)
    peringatan = cek_tanda_bahaya(s.usia, s.jawaban, s.tb)
    s.skor = skor
    tambah("assistant", susun_laporan(terpilih, peringatan))
    tambah("assistant", "Apakah Anda ingin konsultasi penyakit lain?")
    s.tahap = "hasil"


def susun_laporan(terpilih, peringatan):
    bagian = []
    if peringatan:
        baris = ["**Tanda bahaya yang terdeteksi:**"]
        for tingkat, pesan in peringatan:
            tindak = "Segera ke fasilitas kesehatan/IGD" if tingkat == "darurat" else "Periksa ke dokter"
            baris.append(f"- {pesan} (*{tindak}*)")
        bagian.append("\n".join(baris))

    if not terpilih:
        bagian.append(
            "**Hasil Analisa:** Gejala yang dijawab belum cukup mencapai ambang keyakinan diagnosa. "
            "Jika bayi tampak tidak sehat, segera periksakan ke tenaga kesehatan."
        )
    else:
        kode, cf = terpilih[0]
        baris = [f"**Kemungkinan Terbesar: {NAMA[kode]} ({cf * 100:.1f}%)**"]
        if len(terpilih) > 1:
            lain = ", ".join(f"{NAMA[k]} ({v * 100:.1f}%)" for k, v in terpilih[1:])
            baris.append(f"Kemungkinan lain: {lain}.")
        baris.append(f"\n{DESKRIPSI.get(kode, '')}")
        baris.append(f"\n**Saran awal:** {SARAN.get(kode, '')}")
        bagian.append("\n".join(baris))

    bagian.append(
        "_Informasi ini bersifat awal berdasarkan sistem pakar dan bukan pengganti pemeriksaan dokter._"
    )
    return "\n\n".join(bagian)


def lanjut_konsultasi():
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

# ---------- Tampilan ----------
st.markdown(
    """
    <div class="header-hijau">
        <h1>👶 Konsultasi Pakar Penyakit Bayi</h1>
        <p>Sistem Pakar Diagnosa Awal dengan Metode Forward Chaining & Certainty Factor</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if s.tahap != "profil":
    usia_info = format_usia(s.usia)
    topik_info = "Semua Penyakit" if s.kode_penyakit == "SEMUA" else NAMA.get(s.kode_penyakit, "-")
    st.markdown(
        f'<div class="info-pasien">🌿 <b>Pasien:</b> {s.nama_pasien} &nbsp;|&nbsp; '
        f'<b>Usia:</b> {usia_info} &nbsp;|&nbsp; <b>Topik:</b> {topik_info}</div>',
        unsafe_allow_html=True,
    )

if s.tahap == "tanya" and s.antrian:
    st.progress(
        min((s.idx + 1) / len(s.antrian), 1.0),
        text=f"Pertanyaan {min(s.idx + 1, len(s.antrian))} dari {len(s.antrian)}",
    )

for peran, teks in s.pesan:
    with st.chat_message(peran):
        st.markdown(teks)

if s.tahap == "profil":
    with st.form("form_profil"):
        st.text_input("Nama Bayi / Orang Tua", placeholder="Contoh: Bayi Raka", key="input_nama")
        st.text_input(
            "Usia Bayi (bulan, isi 0 jika < 1 bulan)",
            placeholder="Contoh: 0, 1.5, atau 2,5",
            key="input_usia",
        )
        st.form_submit_button("Mulai Konsultasi", on_click=kirim_profil, use_container_width=True)

elif s.tahap == "pilih_penyakit":
    st.markdown("**Daftar Penyakit Bayi:**")
    for kode in URUTAN_PENYAKIT:
        st.button(
            NAMA[kode].upper(),
            key=f"btn_p_{kode}",
            on_click=pilih_penyakit,
            args=(kode,),
            use_container_width=True,
        )
    st.button(
        "SEMUA GEJALA (DIAGNOSA UMUM)",
        key="btn_p_semua",
        on_click=pilih_penyakit,
        args=("SEMUA",),
        use_container_width=True,
    )
    st.button("Exit", key="btn_exit_pilih_penyakit", on_click=keluar_konsultasi, use_container_width=True)

elif s.tahap == "tb":
    tb_aktif = daftar_tb_aktif(s.kode_penyakit)
    label_p = "Semua Penyakit" if s.kode_penyakit == "SEMUA" else NAMA.get(s.kode_penyakit, "")
    st.markdown(
        f'<div class="kartu-pertanyaan">'
        f'<div class="header-pertanyaan"><span>Tanda Bahaya — {label_p}</span>'
        f'<span class="badge-pertanyaan">Tahap Awal</span></div>'
        f'Centang kondisi tanda bahaya yang muncul pada bayi sesuai penyakit yang dipilih.</div>',
        unsafe_allow_html=True,
    )
    st.button("Exit", key="btn_exit_tb_atas", on_click=keluar_konsultasi, use_container_width=True)
    with st.form("form_tb"):
        for kode, teks in tb_aktif.items():
            st.checkbox(teks, key=f"tb_{kode}")
        st.form_submit_button("Lanjut ke Pertanyaan Gejala", on_click=kirim_tb, use_container_width=True)
    st.button("Exit", key="btn_exit_tb_bawah", on_click=keluar_konsultasi, use_container_width=True)

elif s.tahap == "tanya":
    kode_g = s.antrian[s.idx]
    label_p = "Semua Penyakit" if s.kode_penyakit == "SEMUA" else NAMA.get(s.kode_penyakit, "")
    st.markdown(
        f'<div class="kartu-pertanyaan">'
        f'<div class="header-pertanyaan"><span>Pertanyaan Gejala — {label_p}</span>'
        f'<span class="badge-pertanyaan">{s.idx + 1} / {len(s.antrian)}</span></div>'
        f'Pilih tingkat keyakinan jawaban Anda untuk pertanyaan di atas.</div>',
        unsafe_allow_html=True,
    )
    st.button("Exit", key=f"btn_exit_atas_{s.idx}", on_click=keluar_konsultasi, use_container_width=True)

    pilihan = ["Ya", "Ragu-ragu", "Tidak"]
    for kolom, p in zip(st.columns(len(pilihan)), pilihan):
        kolom.button(p, key=f"btn_j_{s.idx}_{p}", on_click=jawab, args=(p,), use_container_width=True)

    st.button("Exit", key=f"btn_exit_bawah_{s.idx}", on_click=keluar_konsultasi, use_container_width=True)

else:  # hasil
    with st.expander("Lihat rincian perhitungan Certainty Factor"):
        tabel = pd.DataFrame(
            {
                "Kode": list(s.skor.keys()),
                "Penyakit": [NAMA.get(k, k) for k in s.skor.keys()],
                "Keyakinan (%)": [round(v * 100, 1) for v in s.skor.values()],
            }
        )
        st.dataframe(tabel, hide_index=True, use_container_width=True)

    st.button("Ya, lanjut", key="btn_lanjut_ya", on_click=lanjut_konsultasi, use_container_width=True)
    st.button("Tidak, selesai", key="btn_lanjut_tidak", on_click=reset, use_container_width=True)
    st.button("Exit", key="btn_exit_hasil", on_click=keluar_konsultasi, use_container_width=True)
