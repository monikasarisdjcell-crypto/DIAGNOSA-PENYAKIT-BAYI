# Chatbot Pakar Diagnosa Penyakit Bayi

Sistem pakar berbasis web (Streamlit) untuk memberi informasi awal tentang 8 penyakit umum pada bayi
dengan metode forward chaining dan Certainty Factor (CF).

Penyakit: batuk pilek (ISPA ringan), demam, diare, ruam popok, biang keringat, sembelit,
sariawan jamur (oral thrush), dan bayi kuning (ikterus neonatorum).

> Hasil hanya informasi awal dan bukan pengganti pemeriksaan dokter.
> Nilai CF pakar pada `rule_base.csv` adalah contoh awal dan harus divalidasi oleh dokter anak/bidan.

## Struktur file

| File | Isi |
|---|---|
| `app.py` | Antarmuka chatbot (Streamlit) |
| `inferensi.py` | Mesin inferensi: perhitungan CF, pemilihan hasil, aturan tanda bahaya |
| `gejala.csv` | 35 gejala beserta kategori dan teks pertanyaan |
| `penyakit.csv` | 8 penyakit beserta deskripsi dan saran penanganan awal |
| `rule_base.csv` | Basis aturan: penyakit, gejala, dan CF pakar |
| `requirements.txt` | Daftar library |

## Menjalankan di komputer

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud

1. Upload semua file di atas ke repositori GitHub (semua di folder utama).
2. Buka share.streamlit.io, login dengan GitHub, lalu pilih **New app**.
3. Pilih repositori, branch, dan isi **Main file path** dengan `app.py`.
4. Tekan **Deploy**. Setiap commit baru ke GitHub akan memperbarui aplikasi.

## Rumus Certainty Factor

- CF gejala = CF pakar x CF user (Ya = 1, Ragu-ragu = 0,5, Tidak = 0)
- CF kombinasi = CF lama + CF baru x (1 - CF lama)
- Persentase keyakinan = CF kombinasi x 100%

## Mengubah basis pengetahuan

Ubah nilai pada `rule_base.csv` (kolom `cf_pakar`) atau tambah gejala/penyakit di file CSV masing-masing
tanpa mengubah kode program. Kategori gejala di `gejala.csv` harus salah satu dari:
Umum, Pernapasan, Pencernaan, Kulit, Mulut, Kuning.
