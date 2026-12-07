# ⚡ Simulasi Kapasitansi Saluran Transmisi

**Analisis Kapasitansi dan Charging Current pada Kawat Sejajar dan Kabel Koaksial**

Proyek Akhir Mata Kuliah **Medan Elektromagnetik** (Hayt & Buck, Bab 6)
Program Studi Pendidikan Teknik Elektro · Fakultas Teknik · Universitas Negeri Jakarta · **Kelompok 4**

## Deskripsi Proyek
Aplikasi web interaktif berbasis Python Streamlit untuk menghitung dan memvisualisasikan kapasitansi serta arus pengisian (*charging current*) pada dua model saluran: **dua kawat sejajar** (saluran udara) dan **kabel koaksial** (kabel bawah tanah).

## Tujuan Aplikasi
- Menghitung kapasitansi kawat sejajar dan kabel koaksial.
- Menghitung arus pengisian akibat tegangan AC.
- Memperlihatkan pengaruh perubahan parameter terhadap kapasitansi dan arus pengisian.
- Membantu mahasiswa memahami penerapan kapasitansi pada sistem transmisi tenaga listrik.

## Fitur
- 4 menu sidebar: Beranda (dashboard kartu fitur), Kawat Sejajar, Kabel Koaksial, Perbandingan.
- Desain clean engineering dashboard (tema terang, aksen navy dan biru elektrik) dengan tema di `.streamlit/config.toml`.
- Persamaan dan asumsi model tersedia pada expander "Model, persamaan, dan asumsi" di tiap halaman simulasi.
- Validasi input (D > 2r untuk kawat sejajar, b > a untuk koaksial) dengan pesan error yang jelas.
- Peta ekipotensial dan garis medan listrik (Plotly, solusi analitik) serta visualisasi penampang SVG yang berubah mengikuti input.
- 5 grafik Plotly interaktif per model (jarak, jari-jari, panjang, frekuensi, tegangan) dengan penjelasan dan penanda titik parameter saat ini.
- Halaman perbandingan dengan tabel dan kesimpulan otomatis yang mengikuti nilai input.
- Hasil dalam notasi ilmiah dan awalan SI (pF, nF, µF, A, dll.). Seluruh perhitungan dalam satuan SI.

## Teori dan Rumus
Dengan ε = ε₀·εr dan ε₀ = 8,854 × 10⁻¹² F/m:

| Besaran | Persamaan |
|---|---|
| Kawat sejajar, kapasitansi per panjang | C′ = πε / arccosh(D / 2r)  (F/m), syarat D > 2r |
| Koaksial, kapasitansi per panjang | C′ = 2πε / ln(b / a)  (F/m), syarat b > a |
| Kapasitansi total | C = C′ · L |
| Arus pengisian | Ic = 2π f C V |

### Asumsi model
- Simulasi analitik ideal, **bukan** hasil pengukuran eksperimen.
- Konduktor silindris lurus, panjang, identik; efek ujung diabaikan.
- Dielektrik homogen, linear, tanpa rugi; tanpa korona.
- Kawat sejajar: kapasitansi antarkonduktor; pengaruh tanah dan fasa lain tidak dimodelkan.
- V adalah tegangan rms antarkonduktor (koaksial: inti terhadap selubung).

## Struktur Proyek
```
electromagnetic_capacitance/
├── app.py
├── requirements.txt
├── README.md
└── .streamlit/
    └── config.toml
```

## Menjalankan Secara Lokal
Prasyarat: Python 3.9+.
```bash
cd electromagnetic_capacitance
python -m venv venv
# Windows: venv\Scripts\activate    |  macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Aplikasi terbuka di `http://localhost:8501`.

## Mengunggah ke GitHub
1. Buat repository baru di https://github.com (mis. `electromagnetic-capacitance`), tanpa README awal.
2. Di folder proyek:
```bash
git init
git add .
git commit -m "Simulasi kapasitansi saluran transmisi"
git branch -M main
git remote add origin https://github.com/USERNAME/electromagnetic-capacitance.git
git push -u origin main
```
Pastikan `app.py` dan `requirements.txt` berada di root repository.

## Deployment di Streamlit Community Cloud
1. Buka https://share.streamlit.io dan masuk dengan akun GitHub.
2. Klik **Create app** (atau **New app**) → pilih repository, branch `main`, dan *Main file path* `app.py`.
3. Klik **Deploy**. Streamlit akan memasang paket dari `requirements.txt`.
4. Setiap `git push` ke branch tersebut akan memperbarui aplikasi otomatis.

## Lisensi / Catatan
Dibuat untuk keperluan akademik. Hasil simulasi tidak menggantikan perhitungan standar untuk perancangan saluran sesungguhnya.
