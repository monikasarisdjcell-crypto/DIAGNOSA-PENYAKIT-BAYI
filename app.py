"""Chatbot sistem pakar diagnosa penyakit bayi (Streamlit), tampilan hijau.

Alur: Login -> Menu keluhan -> Tanda bahaya -> Tanya gejala -> Hasil -> Lanjut/selesai
Jalankan: streamlit run app.py
"""
from html import escape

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

st.set_page_config(page_title="Bayi Sehat Care", page_icon="👶", layout="centered")

# ---------- tema hijau ----------
HIJAU = "#2e9e5b"
HIJAU_TUA = "#1f7a43"
HIJAU_MUDA = "#e3f4ea"
GARIS = "#cfe5d8"
MERAH = "#d9534f"

CSS = """
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {max-width: 540px; padding-top: 1.5rem; padding-bottom: 3rem;}

/* tombol hijau selebar kolom */
.stButton button, .stFormSubmitButton button,
div[data-testid="stFormSubmitButton"] button {
    width: 100%; background: %HIJAU% !important; border: none !important;
    border-radius: 6px; padding: .6rem 1rem; min-height: 2.6rem;
}
.stButton button p, .stFormSubmitButton button p,
div[data-testid="stFormSubmitButton"] button p {
    color: #fff !important; font-weight: 600; font-size: .85rem; letter-spacing: .03em;
}
.stButton button:hover, .stFormSubmitButton button:hover,
div[data-testid="stFormSubmitButton"] button:hover {background: %TUA% !important;}
.st-key-kembali_login button {background: %TUA% !important;}
.st-key-keluar button {background: %MERAH% !important;}

/* kotak form */
div[data-testid="stForm"] {border: 1px solid %GARIS%; border-radius: 10px;}

/* bilah judul */
.app-bar {
    background: %HIJAU%; color: #fff; padding: .7rem 1rem; border-radius: 8px;
    margin-bottom: .9rem; display: flex; justify-content: space-between;
    align-items: center; gap: .6rem;
}
.app-bar b {font-size: 1.05rem;}
.app-bar small {font-size: .7rem; opacity: .92; text-align: right;}

/* logo dan salam di halaman login */
.logo {text-align: center; font-size: 2.8rem; line-height: 1.1; margin-top: .4rem;}
.logo-teks {text-align: center; font-size: 1.9rem; font-weight: 700; color: %HIJAU%;}
.logo-teks span {font-weight: 300; color: %TUA%; font-style: italic;}
.salam {text-align: center; font-weight: 700; margin: .4rem 0 1rem; font-size: 1.15rem;}

/* gelembung chat: bot di kiri, pengguna di kanan */
div[class*="st-key-bot_"] {
    background: %MUDA%; border-radius: 10px; padding: .6rem .9rem;
    margin: .35rem 0; width: 90%; font-size: .92rem;
}
div[class*="st-key-user_"] {
    background: #fff; border: 1px solid %GARIS%; border-right: 5px solid %HIJAU%;
    border-radius: 10px; padding: .5rem .9rem; margin: .35rem 0 .35rem auto;
    width: fit-content; max-width: 85%; font-size: .92rem; text-align: right;
}
div[class*="st-key-bot_"] p, div[class*="st-key-user_"] p {margin: 0 0 .4rem;}
div[class*="st-key-bot_"] p:last-child, div[class*="st-key-user_"] p:last-child {margin: 0;}
</style>
"""
for token, nilai in {
    "%HIJAU%": HIJAU, "%TUA%": HIJAU_TUA, "%MUDA%": HIJAU_MUDA,
    "%GARIS%": GARIS, "%MERAH%": MERAH,
}.items():
    CSS = CSS.replace(token, nilai)
st.markdown(CSS, unsafe_allow_html=True)


# ---------- basis pengetahuan ----------
@st.cache_data
def muat():
    return muat_data()


gejala, penyakit, rule = muat()
NAMA = dict(zip(penyakit["kode"], penyakit["nama"]))
DATA_PENYAKIT = penyakit.set_index("kode").to_dict("index")
URUT_GEJALA = list(gejala["kode"])

# Menu keluhan: penyakit yang dicek, pertanyaan tanda bahaya, dan gejala tambahan
MENU = {
    "BATUK PILEK": {"penyakit": ["P01"], "tb": ["TB01", "TB02", "TB03", "TB04"], "extra": []},
    "DEMAM": {"penyakit": ["P02"], "tb": ["TB01", "TB02", "TB03", "TB04"], "extra": ["G05"]},
    "DIARE DAN SEMBELIT": {"penyakit": ["P03", "P06"], "tb": ["TB02", "TB04"], "extra": []},
    "RUAM POPOK DAN BIANG KERINGAT": {"penyakit": ["P04", "P05"], "tb": ["TB02", "TB04"], "extra": []},
    "SARIAWAN JAMUR": {"penyakit": ["P07"], "tb": ["TB02", "TB04"], "extra": []},
    "BAYI KUNING": {
        "penyakit": ["P08"],
        "tb": ["TB02", "TB04", "TB05", "TB06", "TB07", "TB08"],
        "extra": ["G06"],
    },
}


def gejala_menu(nama_menu):
    """Gejala yang ditanyakan = semua gejala pada aturan penyakit menu + gejala tambahan."""
    m = MENU[nama_menu]
    kode = set(rule.loc[rule["penyakit"].isin(m["penyakit"]), "gejala"]) | set(m["extra"])
    return [k for k in URUT_GEJALA if k in kode]


def pct(nilai):
    return f"{nilai * 100:.1f}".replace(".", ",") + "%"


# ---------- state dan alur ----------
def reset_semua():
    s = st.session_state
    s.tahap = "login"
    s.nama = ""
    s.bayi = ""
    s.usia = 0
    s.error_login = False
    s.menu = None
    s.pesan = []
    s.tb = {}
    s.jawaban = {}
    s.antrian = []
    s.idx = 0
    s.skor_menu = {}
    s.input_nama = ""
    s.input_bayi = ""
    s.input_usia = 0


def ke_menu():
    s = st.session_state
    s.tahap = "menu"
    s.menu = None
    s.pesan = []
    s.tb = {}
    s.jawaban = {}
    s.antrian = []
    s.idx = 0


def ke_login():
    st.session_state.tahap = "login"


def masuk():
    s = st.session_state
    nama = s.input_nama.strip()
    if not nama:
        s.error_login = True
        return
    s.error_login = False
    s.nama = nama
    s.bayi = s.input_bayi.strip()
    s.usia = int(s.input_usia)
    ke_menu()


def keluar():
    st.session_state.tahap = "keluar"


def tambah(peran, teks):
    st.session_state.pesan.append((peran, teks))


def pilih_menu(nama_menu):
    s = st.session_state
    s.menu = nama_menu
    s.tb = {}
    s.jawaban = {}
    for kode in PERTANYAAN_TANDA_BAHAYA:
        s[f"tb_{kode}"] = False
    s.pesan = [
        ("user", nama_menu.capitalize()),
        (
            "assistant",
            f"Baik, kita periksa keluhan **{nama_menu.lower()}**. "
            "Apakah bayi mengalami salah satu **tanda bahaya** berikut? "
            "Centang yang sesuai, atau langsung tekan Lanjut jika tidak ada.",
        ),
    ]
    s.tahap = "tb"


def kirim_tb():
    s = st.session_state
    kode_tb = MENU[s.menu]["tb"]
    s.tb = {k: bool(s.get(f"tb_{k}", False)) for k in kode_tb}
    dipilih = [PERTANYAAN_TANDA_BAHAYA[k] for k, v in s.tb.items() if v]
    tambah("user", "; ".join(dipilih) if dipilih else "Tidak ada")
    if [p for t, p in cek_tanda_bahaya(s.usia, {}, s.tb) if t == "darurat"]:
        tambah(
            "assistant",
            "**Peringatan:** kondisi yang Anda centang termasuk tanda bahaya. "
            "Sebaiknya segera bawa bayi ke fasilitas kesehatan atau IGD, tidak perlu menunggu hasil chatbot ini. "
            "Jika ingin, kita tetap lanjutkan pertanyaan berikut.",
        )
    tambah("assistant", "Sekarang saya tanyakan beberapa gejala. Jawab sesuai kondisi bayi saat ini.")
    s.antrian = gejala_menu(s.menu)
    s.idx = 0
    s.tahap = "tanya"
    tanya_berikutnya()


def pertanyaan(kode):
    return gejala.loc[gejala["kode"] == kode, "pertanyaan"].iloc[0]


def tanya_berikutnya():
    s = st.session_state
    if s.idx >= len(s.antrian):
        selesai()
    else:
        tambah("assistant", pertanyaan(s.antrian[s.idx]))


def jawab(pilihan):
    s = st.session_state
    tambah("user", pilihan)
    s.jawaban[s.antrian[s.idx]] = CF_USER[pilihan]
    s.idx += 1
    tanya_berikutnya()


def selesai():
    s = st.session_state
    semua = hitung_cf(s.jawaban, rule)
    s.skor_menu = {k: v for k, v in semua.items() if k in MENU[s.menu]["penyakit"]}
    terpilih = pilih_hasil(s.skor_menu)
    peringatan = cek_tanda_bahaya(s.usia, s.jawaban, s.tb)
    tambah("assistant", susun_laporan(terpilih, peringatan))
    tambah("assistant", "Apakah Anda ingin konsultasi permasalahan lain?")
    s.tahap = "hasil"


def susun_laporan(terpilih, peringatan):
    bagian = []
    if peringatan:
        baris = ["**Tanda bahaya yang terdeteksi:**"]
        for tingkat, pesan in peringatan:
            aksi = "Segera ke fasilitas kesehatan/IGD" if tingkat == "darurat" else "Periksakan ke dokter"
            baris.append(f"- {pesan} ({aksi})")
        bagian.append("\n".join(baris))

    if not terpilih:
        bagian.append(
            "**Hasil:** gejala yang Anda sebutkan belum cukup untuk menyimpulkan penyakit tertentu. "
            "Jika bayi tampak tidak sehat, sebaiknya konsultasikan ke tenaga kesehatan."
        )
    else:
        kode, cf = terpilih[0]
        baris = [f"**Kemungkinan terbesar: {NAMA[kode]} ({pct(cf)})**"]
        if len(terpilih) > 1:
            lain = ", ".join(f"{NAMA[k]} ({pct(v)})" for k, v in terpilih[1:])
            baris.append(f"Kemungkinan lain: {lain}.")
        baris.append(f"\n{DATA_PENYAKIT[kode]['deskripsi']}")
        baris.append(f"\n**Saran penanganan awal:** {DATA_PENYAKIT[kode]['saran']}")
        bagian.append("\n".join(baris))

    bagian.append(
        "_Hasil ini hanya informasi awal berdasarkan sistem pakar dan bukan pengganti "
        "pemeriksaan dokter. Jika kondisi bayi memburuk atau Anda ragu, segera ke fasilitas kesehatan._"
    )
    return "\n\n".join(bagian)


# ---------- komponen tampilan ----------
def bar(judul, info=""):
    st.markdown(
        f'<div class="app-bar"><b>{escape(judul)}</b><small>{info}</small></div>',
        unsafe_allow_html=True,
    )


def info_pengguna():
    s = st.session_state
    usia = "di bawah 1 bln" if s.usia == 0 else f"{s.usia} bln"
    return f"{escape(s.nama)} | Bayi {escape(s.bayi or '-')} ({usia})"


def tampil_pesan():
    for i, (peran, teks) in enumerate(st.session_state.pesan):
        with st.container(key=f"{'bot' if peran == 'assistant' else 'user'}_{i}"):
            st.markdown(teks)


if "tahap" not in st.session_state:
    reset_semua()
s = st.session_state

# ---------- halaman ----------
if s.tahap == "login":
    st.markdown('<div class="logo">👶</div>', unsafe_allow_html=True)
    st.markdown('<div class="logo-teks">Bayi Sehat <span>Care</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="salam">Selamat Datang</div>', unsafe_allow_html=True)
    with st.form("form_login"):
        st.text_input("Nama orang tua", key="input_nama", placeholder="Contoh: Ibu Sari")
        st.text_input("Nama bayi (opsional)", key="input_bayi")
        st.number_input(
            "Usia bayi (bulan, isi 0 jika di bawah 1 bulan)",
            min_value=0, max_value=12, step=1, key="input_usia",
        )
        st.form_submit_button("MULAI KONSULTASI", on_click=masuk)
    if s.error_login:
        st.error("Nama orang tua wajib diisi.")
    st.caption("Informasi awal berbasis sistem pakar (Certainty Factor), bukan pengganti pemeriksaan dokter.")

elif s.tahap == "menu":
    bar("Konsultasi Bayi Sehat", info_pengguna())
    for i, nama_menu in enumerate(MENU):
        st.button(nama_menu, key=f"menu_{i}", on_click=pilih_menu, args=(nama_menu,))
    st.write("")
    kiri, kanan = st.columns(2)
    kiri.button("↩ Kembali ke Login", key="kembali_login", on_click=ke_login)
    kanan.button("⛔ Keluar Aplikasi", key="keluar", on_click=keluar)

elif s.tahap in ("tb", "tanya", "hasil"):
    bar(s.menu.title(), info_pengguna())
    if s.tahap == "tanya":
        st.caption(f"Pertanyaan {s.idx + 1} dari {len(s.antrian)}")
    tampil_pesan()

    if s.tahap == "tb":
        with st.form("form_tb"):
            for kode in MENU[s.menu]["tb"]:
                st.checkbox(PERTANYAAN_TANDA_BAHAYA[kode], key=f"tb_{kode}")
            st.form_submit_button("LANJUT", on_click=kirim_tb)

    elif s.tahap == "tanya":
        for p in ["Ya", "Ragu-ragu", "Tidak"]:
            st.button(p, key=f"btn_{s.idx}_{p}", on_click=jawab, args=(p,))

    else:  # hasil
        st.button("Ya, lanjut", key="lanjut", on_click=ke_menu)
        st.button("Tidak, selesai", key="selesai", on_click=keluar)
        with st.expander("Lihat rincian perhitungan Certainty Factor"):
            tabel = pd.DataFrame(
                {
                    "Penyakit": [NAMA[k] for k in s.skor_menu],
                    "Keyakinan (%)": [round(v * 100, 1) for v in s.skor_menu.values()],
                }
            )
            st.dataframe(tabel, hide_index=True, width="stretch")

else:  # keluar
    st.markdown('<div class="logo">👶</div>', unsafe_allow_html=True)
    st.markdown('<div class="salam">Terima kasih telah menggunakan Bayi Sehat Care</div>', unsafe_allow_html=True)
    st.info("Semoga bayi Anda selalu sehat. Jika kondisi bayi memburuk, segera ke fasilitas kesehatan.")
    st.button("KEMBALI KE LOGIN", key="ulang", on_click=reset_semua)
