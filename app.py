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
    'P09': 'Pneumonia (Infeksi Paru)',
    'P10': 'Bronkiolitis (Radang Saluran Napas Kecil)',
    'P11': 'Gangguan Hati atau Saluran Empedu',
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
    ('G39', 'Apakah napas bayi lebih cepat dari biasanya?', 'P09', 0.8),
    ('G40', 'Apakah dinding dada bayi tertarik ke dalam saat bernapas?', 'P09', 1.0),
    ('G41', 'Apakah cuping hidung bayi kembang kempis?', 'P09', 0.6),
    ('G42', 'Apakah bayi merintih saat bernapas?', 'P09', 0.8),
    ('G43', 'Apakah napas bayi berbunyi "ngik-ngik"?', 'P10', 0.8),
    ('G44', 'Apakah batuk bayi makin sering setelah pilek?', 'P10', 0.6),
    ('G45', 'Apakah napas bayi sempat berhenti sebentar?', 'P10', 0.6),
    ('G46', 'Apakah bayi menyusu terputus-putus karena sulit bernapas?', 'P10', 0.6),
    ('G47', 'Apakah tinja bayi pucat seperti dempul?', 'P11', 1.0),
    ('G48', 'Apakah kuning pada bayi menetap lebih dari 2 minggu?', 'P11', 0.8),
    ('G49', 'Apakah perut bayi tampak membesar?', 'P11', 0.6),
    ('G50', 'Apakah berat badan bayi sulit naik?', 'P11', 0.4),
]

# Keluhan utama -> penyakit yang diperiksa
KATEGORI = {
    "Batuk, pilek, atau sesak": ["P01", "P09", "P10"],
    "Badan panas": ["P02"],
    "Masalah BAB": ["P03", "P06"],
    "Masalah kulit": ["P04", "P05"],
    "Masalah mulut": ["P07"],
    "Kulit atau mata kuning": ["P08", "P11"],
}

BAHAYA = [
    "Apakah usia bayi di bawah 3 bulan dan suhunya 38°C atau lebih?",
    "Apakah bayi sesak napas atau bibirnya kebiruan?",
    "Apakah bayi sangat lemas, tidak mau menyusu, kejang, atau popoknya jauh lebih jarang basah?",
    "Apakah popoknya sering basah?",
    "Apakah kuning muncul pada hari pertama setelah lahir?",
]
UMUM = "Diagnosa Umum"

# Diagnosa umum: tanyakan 2 gejala kunci tiap penyakit. Gejala lainnya
# hanya ditanyakan kalau salah satu gejala kunci dialami.
KUNCI = {
    "P01": ["G01", "G04"], "P02": ["G06", "G07"], "P03": ["G11", "G12"], "P04": ["G16", "G18"],
    "P05": ["G20", "G21"], "P06": ["G24", "G25"], "P07": ["G29", "G30"], "P08": ["G34", "G35"],
    "P09": ["G39", "G40"], "P10": ["G43", "G44"], "P11": ["G47", "G48"],
}

# Kemungkinan penyebab, urutannya sama dengan daftar BAHAYA
PENYEBAB = [
    [
        'Demam atau pneumonia (infeksi paru)',
    ],
    [
        'Pneumonia (infeksi paru)',
        'Bronkiolitis (radang saluran napas kecil)',
    ],
    [
        'Demam',
        'Pneumonia (infeksi paru)',
        'Sariawan jamur (hanya bisa membuat malas menyusu, tidak menyebabkan lemas berat atau kejang)',
        'Dehidrasi (kekurangan cairan)',
    ],
    [
        'Ruam popok',
        'Biang keringat',
    ],
    [
        'Bayi kuning (ikterus neonatorum)',
        'Gangguan Hati atau Saluran Empedu',
    ],
]
PILIHAN = {"Tidak": 0.0, "Iya": 0.8, "Kadang-kadang": 0.4}
PERINGATAN = "Segera bawa bayi ke dokter atau IGD."


def pertanyaan_berikutnya(jawaban, kategori):
    """Pertanyaan selanjutnya sesuai keluhan yang dipilih."""
    if kategori == UMUM:
        for p, kunci in KUNCI.items():
            for kode in kunci:
                if kode not in jawaban:
                    return kode
            if any(jawaban[kode] > 0 for kode in kunci):
                for kode, _, penyakit, _ in GEJALA:
                    if penyakit == p and kode not in jawaban:
                        return kode
        return None
    for kode, _, p, _ in GEJALA:
        if p in KATEGORI[kategori] and kode not in jawaban:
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
    tombol("Ya", "darurat", bahaya=s.i != 3)  # popok basah bukan tanda bahaya
    if s.i + 1 < len(BAHAYA):
        tombol("Tidak", "bahaya", i=s.i + 1)
    else:
        tombol("Tidak", "kategori")
    tombol("Menu Utama", "menu")

elif s.halaman == "darurat":
    if s.i == 3:  # popok sering basah: hanya informasi
        st.info(
            "Popok sering basah itu normal. Tetapi kalau lama tidak diganti atau area popok "
            "lembap, bisa muncul keluhan di bawah ini."
        )
    else:
        st.error(PERINGATAN)
    st.subheader("Kemungkinan penyebab")
    st.markdown("\n".join(f"- {x}" for x in PENYEBAB[s.i]))
    if s.i == 3:
        st.write("Untuk memastikan, lanjutkan lalu pilih keluhan **Masalah kulit**.")
        tombol("Lanjutkan pertanyaan", "bahaya", i=4)
    else:
        tombol("Lanjutkan pertanyaan", "kategori")
    tombol("Menu Utama", "menu")

elif s.halaman == "kategori":
    st.subheader("Apa keluhan utama si kecil?")
    for nama in KATEGORI:
        tombol(nama, "tanya", kategori=nama, jawaban={})
    tombol(UMUM, "tanya", kategori=UMUM, jawaban={})
    tombol("Menu Utama", "menu")

elif s.halaman == "tanya":
    kode = pertanyaan_berikutnya(s.jawaban, s.kategori)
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
        # Penyakit serius (P09-P11) didahulukan supaya tidak tertutup penyakit ringan
        gawat = [h for h in hasil if h[0] in ("P09", "P10", "P11")]
        p, v = (gawat or hasil)[0]
        if gawat and not s.bahaya:
            st.error(PERINGATAN)
        st.subheader("Hasil diagnosa")
        st.write(f"**{PENYAKIT[p]}** ({v * 100:.1f}%)")
        st.progress(min(v, 1.0))
    else:
        st.write("Tidak ada gejala yang cocok. Jika si kecil tetap tampak tidak sehat, periksakan ke dokter.")
    tombol("Menu Utama", "menu")

else:
    st.write("Terima kasih, Bunda/Ayah. Semoga si kecil sehat selalu.")
    tombol("Kembali ke Menu", "menu")

st.caption("Hasil hanya perkiraan, bukan diagnosis. Periksakan ke dokter atau bidan.")
