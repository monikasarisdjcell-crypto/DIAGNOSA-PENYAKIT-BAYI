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

# Dua gejala kunci per penyakit. Kalau keduanya dijawab "Tidak",
# gejala lain penyakit itu dilewati.
KUNCI = {
    "P01": ["G01", "G04"], "P02": ["G06", "G07"], "P03": ["G11", "G12"], "P04": ["G16", "G18"],
    "P05": ["G20", "G21"], "P06": ["G24", "G25"], "P07": ["G29", "G30"], "P08": ["G34", "G35"],
}

BAHAYA = [
    "Apakah usia bayi di bawah 3 bulan dan suhunya 38°C atau lebih?",
    "Apakah bayi sesak napas atau bibirnya kebiruan?",
    "Apakah bayi sangat lemas, tidak mau menyusu, atau kejang?",
    "Apakah popoknya jauh lebih jarang basah?",
    "Apakah kuning muncul pada hari pertama setelah lahir?",
]
# Kemungkinan penyebab, urutannya sama dengan daftar BAHAYA
PENYEBAB = [
    [
        'Infeksi virus',
        'Infeksi saluran kemih',
        'Pneumonia (infeksi paru)',
        'Sepsis (infeksi darah)',
        'Meningitis (infeksi selaput otak)',
        'Kepanasan karena pakaian atau bedong terlalu tebal',
    ],
    [
        'Pneumonia (infeksi paru)',
        'Bronkiolitis (radang saluran napas kecil)',
        'Tersedak atau jalan napas tersumbat',
        'Kelainan jantung bawaan',
        'Sepsis (infeksi darah)',
    ],
    [
        'Sepsis (infeksi darah)',
        'Meningitis (infeksi selaput otak)',
        'Gula darah rendah',
        'Dehidrasi (kekurangan cairan)',
        'Kejang demam (biasanya usia 6 bulan ke atas)',
    ],
    [
        'Dehidrasi karena diare atau muntah',
        'Kurang asupan ASI atau susu',
        'Demam atau cuaca sangat panas',
        'Gangguan ginjal atau saluran kemih',
    ],
    [
        'Ketidakcocokan golongan darah ibu dan bayi',
        'Kekurangan enzim G6PD',
        'Infeksi sejak dalam kandungan atau saat lahir',
        'Gangguan hati atau saluran empedu',
    ],
]
PILIHAN = {"Tidak": 0.0, "Kurang yakin": 0.4, "Cukup yakin": 0.6, "Yakin": 0.8, "Sangat yakin": 1.0}
PERINGATAN = "Segera bawa bayi ke dokter atau IGD."


def pertanyaan_berikutnya(jawaban):
    """Cari pertanyaan selanjutnya berdasarkan jawaban sebelumnya."""
    for p, kunci in KUNCI.items():
        for kode in kunci:
            if kode not in jawaban:
                return kode
        if any(jawaban[kode] > 0 for kode in kunci):
            for kode, _, penyakit, _ in GEJALA:
                if penyakit == p and kode not in jawaban:
                    return kode
    return None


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
    tombol("Mulai Diagnosa", "bahaya", i=0, bahaya=False, jawaban={})
    tombol("Exit", "keluar")

elif s.halaman == "bahaya":
    st.caption(f"Cek tanda bahaya {s.i + 1}/{len(BAHAYA)}")
    st.subheader(BAHAYA[s.i])
    tombol("Ya", "darurat", bahaya=True)
    if s.i + 1 < len(BAHAYA):
        tombol("Tidak", "bahaya", i=s.i + 1)
    else:
        tombol("Tidak", "tanya")
    tombol("Menu Utama", "menu")

elif s.halaman == "darurat":
    st.error(PERINGATAN)
    st.subheader("Kemungkinan penyebab")
    st.markdown("\n".join(f"- {x}" for x in PENYEBAB[s.i]))
    tombol("Lanjutkan pertanyaan", "tanya")
    tombol("Menu Utama", "menu")

elif s.halaman == "tanya":
    kode = pertanyaan_berikutnya(s.jawaban)
    if kode is None:
        ke("hasil")
        st.rerun()
    st.caption(f"Pertanyaan ke-{len(s.jawaban) + 1}")
    st.subheader(next(g[1] for g in GEJALA if g[0] == kode))
    for teks, nilai in PILIHAN.items():
        tombol(teks, "tanya", jawaban={**s.jawaban, kode: nilai})
    if s.jawaban:
        sebelumnya = dict(list(s.jawaban.items())[:-1])
        tombol("Kembali", "tanya", jawaban=sebelumnya)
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
