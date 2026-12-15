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

st.set_page_config(page_title="Chatbot Pakar Penyakit Bayi", page_icon="👶")


@st.cache_data
def muat():
    return muat_data()


gejala, penyakit, rule = muat()
NAMA = dict(zip(penyakit["kode"], penyakit["nama"]))
DATA_PENYAKIT = penyakit.set_index("kode").to_dict("index")

# Kategori yang disaring dulu ("Umum" selalu ditanyakan)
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
    "penyakit umum pada bayi (batuk pilek, demam, diare, ruam popok, biang keringat, "
    "sembelit, sariawan jamur, dan bayi kuning). Hasilnya bukan pengganti pemeriksaan dokter.\n\n"
    "Pertama, berapa usia bayi Anda? (isi 0 jika di bawah 1 bulan)"
)


# ---------- state dan alur percakapan ----------
def reset():
    s = st.session_state
    s.pesan = [("assistant", SAPAAN)]
    s.tahap = "usia"
    s.usia = 0
    s.tb = {}
    s.jawaban = {}
    s.antrian = []
    s.idx = 0
    s.input_usia = 0
    for kode in PERTANYAAN_TANDA_BAHAYA:
        s[f"tb_{kode}"] = False


def tambah(peran, teks):
    st.session_state.pesan.append((peran, teks))


def langkah_gejala(kategori):
    return [("gejala", k) for k in gejala.loc[gejala["kategori"] == kategori, "kode"]]


def teks_pertanyaan(langkah):
    jenis, nilai = langkah
    if jenis == "gejala":
        return gejala.loc[gejala["kode"] == nilai, "pertanyaan"].iloc[0]
    return f"Apakah bayi memiliki keluhan {LABEL_KATEGORI[nilai]}?"


def kirim_usia():
    s = st.session_state
    s.usia = int(s.input_usia)
    tambah("user", "Usia bayi: " + ("di bawah 1 bulan" if s.usia == 0 else f"{s.usia} bulan"))
    tambah(
        "assistant",
        "Terima kasih. Apakah bayi mengalami salah satu **tanda bahaya** berikut? "
        "Centang yang sesuai, atau langsung tekan Lanjut jika tidak ada.",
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
            "**Peringatan:** kondisi yang Anda centang termasuk tanda bahaya. "
            "Sebaiknya segera bawa bayi ke fasilitas kesehatan atau IGD, tidak perlu menunggu hasil chatbot ini. "
            "Jika ingin, kita tetap lanjutkan pertanyaan berikut.",
        )
    tambah("assistant", "Saya akan menanyakan beberapa gejala. Jawab sesuai kondisi bayi saat ini.")
    s.antrian = langkah_gejala("Umum") + [("saring", k) for k in KATEGORI]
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
        s.jawaban[nilai] = CF_USER[pilihan]
    elif pilihan == "Ya":  # buka pertanyaan gejala untuk kategori tersebut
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
            "**Hasil:** gejala yang Anda sebutkan belum cukup untuk menyimpulkan penyakit tertentu. "
            "Jika bayi tampak tidak sehat, sebaiknya konsultasikan ke tenaga kesehatan."
        )
    else:
        kode, cf = terpilih[0]
        baris = [f"**Kemungkinan terbesar: {NAMA[kode]} ({cf * 100:.1f}%)**"]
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


if "tahap" not in st.session_state:
    reset()
s = st.session_state

# ---------- tampilan ----------
st.title("👶 Chatbot Pakar Penyakit Bayi")
st.caption("Sistem pakar dengan metode Certainty Factor")

if s.tahap == "tanya" and s.antrian:
    st.progress(min(s.idx / len(s.antrian), 1.0), text="Proses konsultasi")

for peran, teks in s.pesan:
    with st.chat_message(peran):
        st.markdown(teks)

if s.tahap == "usia":
    with st.form("form_usia"):
        st.number_input("Usia bayi (bulan)", min_value=0, max_value=12, step=1, key="input_usia")
        st.form_submit_button("Lanjut", on_click=kirim_usia)

elif s.tahap == "tb":
    with st.form("form_tb"):
        for kode, teks in PERTANYAAN_TANDA_BAHAYA.items():
            st.checkbox(teks, key=f"tb_{kode}")
        st.form_submit_button("Lanjut", on_click=kirim_tb)

elif s.tahap == "tanya":
    jenis, _ = s.antrian[s.idx]
    pilihan = ["Ya", "Tidak"] if jenis == "saring" else ["Ya", "Ragu-ragu", "Tidak"]
    for kolom, p in zip(st.columns(len(pilihan)), pilihan):
        kolom.button(p, key=f"btn_{s.idx}_{p}", on_click=jawab, args=(p,), width="stretch")

else:  # hasil
    with st.expander("Lihat rincian perhitungan Certainty Factor"):
        tabel = pd.DataFrame(
            {
                "Penyakit": [NAMA[k] for k in s.skor],
                "Keyakinan (%)": [round(v * 100, 1) for v in s.skor.values()],
            }
        )
        st.dataframe(tabel, hide_index=True, width="stretch")
    st.button("Mulai konsultasi baru", on_click=reset)
