# Sistem Pakar Kesehatan Bayi (Certainty Factor)
# Jalankan: streamlit run app.py
import streamlit as st

PENYAKIT = {
    'P01': 'Batuk Pilek (ISPA Ringan)',
    'P02': 'Demam',
    'P03': 'Diare',
    'P04': 'Ruam Popok',
    'P05': 'Biang Keringat',
    'P06': 'Sembelit',
    'P07': 'Sariawan Jamur (Oral Thrush)',
    'P08': 'Bayi Kuning (Ikterus Neonatorum)',
}

# (kode, pertanyaan, kode penyakit, CF pakar)
GEJALA = [
    ('G01', 'Apakah hidung bayi meler?', 'P01', 0.8),
    ('G02', 'Apakah hidung bayi tersumbat?', 'P01', 0.8),
    ('G03', 'Apakah bayi sering bersin?', 'P01', 0.6),
    ('G04', 'Apakah bayi batuk ringan?', 'P01', 0.8),
    ('G05', 'Apakah napas bayi berbunyi "grok-grok"?', 'P01', 0.4),
    ('G06', 'Apakah suhu bayi 38°C atau lebih?', 'P02', 1.0),
    ('G07', 'Apakah badan bayi terasa panas?', 'P02', 0.8),
    ('G08', 'Apakah pipi bayi kemerahan?', 'P02', 0.4),
    ('G09', 'Apakah bayi menggigil?', 'P02', 0.6),
    ('G10', 'Apakah tangan dan kaki bayi terasa dingin?', 'P02', 0.4),
    ('G11', 'Apakah BAB bayi cair?', 'P03', 1.0),
    ('G12', 'Apakah bayi BAB lebih sering dari biasanya?', 'P03', 0.8),
    ('G13', 'Apakah tinja bayi berlendir?', 'P03', 0.6),
    ('G14', 'Apakah perut bayi sering berbunyi?', 'P03', 0.4),
    ('G15', 'Apakah mata bayi tampak cekung?', 'P03', 0.6),
    ('G16', 'Apakah pantat bayi kemerahan?', 'P04', 0.8),
    ('G17', 'Apakah lipatan paha bayi merah?', 'P04', 0.6),
    ('G18', 'Apakah kulit di area popok lecet?', 'P04', 0.8),
    ('G19', 'Apakah bayi menangis saat area popok dibersihkan?', 'P04', 0.6),
    ('G20', 'Apakah ada bintik merah kecil di leher atau punggung?', 'P05', 0.8),
    ('G21', 'Apakah ada bintik bening berisi cairan?', 'P05', 0.8),
    ('G22', 'Apakah bayi tampak gatal?', 'P05', 0.4),
    ('G23', 'Apakah bintik muncul saat cuaca panas?', 'P05', 0.6),
    ('G24', 'Apakah bayi jarang BAB?', 'P06', 0.8),
    ('G25', 'Apakah tinja bayi keras atau bulat kecil?', 'P06', 1.0),
    ('G26', 'Apakah bayi mengejan kuat saat BAB?', 'P06', 0.6),
    ('G27', 'Apakah perut bayi terasa keras?', 'P06', 0.6),
    ('G28', 'Apakah ada sedikit darah pada tinja yang keras?', 'P06', 0.4),
    ('G29', 'Apakah ada bercak putih di lidah bayi?', 'P07', 0.6),
    ('G30', 'Apakah ada bercak putih di pipi bagian dalam?', 'P07', 0.8),
    ('G31', 'Apakah bercak putih sulit hilang saat dilap?', 'P07', 1.0),
    ('G32', 'Apakah mulut bayi tampak merah?', 'P07', 0.4),
    ('G33', 'Apakah bayi melepas puting karena mulutnya perih?', 'P07', 0.4),
    ('G34', 'Apakah kulit bayi tampak kuning?', 'P08', 1.0),
    ('G35', 'Apakah bagian putih mata bayi kuning?', 'P08', 1.0),
    ('G36', 'Apakah bayi sangat mengantuk?', 'P08', 0.4),
    ('G37', 'Apakah bayi sulit dibangunkan untuk menyusu?', 'P08', 0.6),
    ('G38', 'Apakah urine bayi berwarna kuning pekat?', 'P08', 0.4),
]

def urutan(*nomor):
    return [f"G{n:02d}" for n in nomor]


KELOMPOK = {
    "Napas dan hidung": urutan(*range(1, 6)),
    "Suhu tubuh": urutan(*range(6, 11)),
    "BAB dan perut": urutan(*range(11, 16), *range(24, 29)),
    "Kulit": urutan(*range(16, 24)),
    "Mulut": urutan(*range(29, 34)),
    "Warna kuning dan kondisi bayi": urutan(*range(34, 39)),
}

BAHAYA = [
    "Apakah usia bayi di bawah 3 bulan dan suhunya 38°C atau lebih?",
    "Apakah bayi sesak napas atau bibirnya kebiruan?",
    "Apakah bayi sangat lemas, tidak mau menyusu, atau kejang?",
    "Apakah popoknya jauh lebih jarang basah?",
    "Apakah kuning muncul pada hari pertama setelah lahir?",
]
PILIHAN = {"Tidak": 0.0, "Kurang yakin": 0.4, "Cukup yakin": 0.6, "Yakin": 0.8, "Sangat yakin": 1.0}
PERINGATAN = "Segera bawa bayi ke dokter atau IGD."


def hitung_cf(jawaban):
    """CF gejala = CF pakar x CF user, lalu dikombinasikan per penyakit."""
    hasil = {}
    for kode, _, p, cf_pakar in GEJALA:
        cf = cf_pakar * jawaban.get(kode, 0.0)
        lama = hasil.get(p, 0.0)
        hasil[p] = lama + cf * (1 - lama)
    return sorted([(p, v) for p, v in hasil.items() if v > 0], key=lambda x: -x[1])


s = st.session_state


def ke(halaman, **data):
    s.update(data, halaman=halaman)


def tombol(teks, halaman, **data):
    st.button(teks, on_click=ke, args=(halaman,), kwargs=data,
              use_container_width=True, type="primary")


st.set_page_config(page_title="Sistem Pakar Kesehatan Bayi")
st.markdown("""<style>
.stButton button, .stFormSubmitButton button {background:#15803d; border-color:#126b33; color:white; padding:0.8rem}
.stButton button:hover, .stFormSubmitButton button:hover {background:#126b33; border-color:#126b33; color:white}
</style>""", unsafe_allow_html=True)
s.setdefault("halaman", "menu")
st.title("Sistem Pakar Kesehatan Bayi")

if s.halaman == "menu":
    st.write("Halo, Bunda/Ayah. Sistem akan membantu memperkirakan kondisi si kecil dari keluhannya.")
    tombol("Mulai Diagnosa", "bahaya", i=0, bahaya=False)
    tombol("Exit", "keluar")

elif s.halaman == "bahaya":
    st.caption(f"Cek tanda bahaya {s.i + 1}/{len(BAHAYA)}")
    st.subheader(BAHAYA[s.i])
    tombol("Ya", "darurat", bahaya=True)
    if s.i + 1 < len(BAHAYA):
        tombol("Tidak", "bahaya", i=s.i + 1)
    else:
        tombol("Tidak", "keluhan")
    tombol("Menu Utama", "menu")

elif s.halaman == "darurat":
    st.error(PERINGATAN)
    tombol("Lanjutkan ke keluhan", "keluhan")
    tombol("Menu Utama", "menu")

elif s.halaman == "keluhan":
    st.subheader("Apa keluhan si kecil?")
    st.write("Buka kelompok keluhan, lalu pilih tingkat keyakinan. Yang tidak dialami biarkan \"Tidak\".")
    jawaban = {}
    with st.form("form_keluhan"):
        for kelompok, kode_list in KELOMPOK.items():
            with st.expander(kelompok):
                for kode, tanya, _, _ in GEJALA:
                    if kode in kode_list:
                        pilihan = st.selectbox(tanya, list(PILIHAN), key=kode)
                        jawaban[kode] = PILIHAN[pilihan]
        kirim = st.form_submit_button("Lihat Hasil Diagnosa", type="primary", use_container_width=True)
    if kirim:
        ke("hasil", jawaban=jawaban)
        st.rerun()
    tombol("Menu Utama", "menu")

elif s.halaman == "hasil":
    if s.bahaya:
        st.error(PERINGATAN)
    hasil = hitung_cf(s.jawaban)
    if hasil:
        st.subheader("Kemungkinan penyakit")
        for p, v in hasil[:3]:
            st.write(f"**{PENYAKIT[p]}** ({v * 100:.1f}%)")
            st.progress(min(v, 1.0))
    else:
        st.write("Tidak ada gejala yang cocok. Jika si kecil tetap tampak tidak sehat, periksakan ke dokter.")
    tombol("Menu Utama", "menu")

else:
    st.write("Terima kasih, Bunda/Ayah. Semoga si kecil sehat selalu.")
    tombol("Kembali ke Menu", "menu")

st.caption("Hasil hanya perkiraan, bukan diagnosis. Periksakan ke dokter atau bidan.")
