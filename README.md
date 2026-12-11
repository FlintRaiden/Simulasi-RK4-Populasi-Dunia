# Simulasi Pertumbuhan Populasi Dunia dengan Metode Runge-Kutta Orde 4 (RK4)

TA-10 Pemodelan dan Simulasi. Simulator interaktif yang membandingkan data populasi dunia 1951-2023 dengan simulasi model logistik yang diselesaikan memakai RK4 manual.

## Studi kasus
- **Data:** `World_Population_Growth.csv` (Kaggle), kolom `Year` dan `Population`, 73 titik tahunan (1951-2023).
- **Model (PDB orde satu):** `dP/dt = r * P * (1 - P / K)`
  - `P`: populasi dunia (miliar jiwa), `r`: laju pertumbuhan intrinsik per tahun, `K`: daya dukung (miliar jiwa).
  - Kondisi awal: `P(1951) = 2.543 miliar jiwa` (`t = 0` pada 1951).
- **Solver:** `rk4_solver` ditulis manual dengan loop (tanpa `scipy.integrate`). Euler hanya dipakai sebagai pembanding di notebook.
- **Tuning:** estimasi awal lewat regresi, lalu grid search kasar ke halus yang meminimalkan RMSE.
- **Hasil tuning:** `r = 0.0264`, `K = 13.12` miliar jiwa, RMSE = 0.0291 miliar jiwa (sekitar 29 juta jiwa, 0.57% dari rata-rata populasi).

## Struktur proyek
```
notebook_simulasi.ipynb      # data -> model -> RK4 -> tuning -> overlay & RMSE -> model_params.json
app.py                       # aplikasi Streamlit (membaca model_params.json)
model_params.json            # parameter hasil notebook, dipakai sebagai nilai awal slider
World_Population_Growth.csv  # dataset
requirements.txt
README.md
```

## Cara menjalankan
```bash
pip install -r requirements.txt
streamlit run app.py
```
Notebook: buka `notebook_simulasi.ipynb` di Jupyter/Colab (letakkan CSV di folder yang sama), lalu Run All. Menjalankan notebook akan menulis ulang `model_params.json`.

## Fitur aplikasi
- Slider `r`, `K`, step size `h`, dan tahun akhir simulasi (sampai 2100).
- Grafik scatter data asli dan garis simulasi RK4.
- RMSE dihitung ulang setiap parameter berubah (hanya pada tahun yang punya data).

## Catatan
- Pada step size yang sama, RK4 jauh lebih akurat daripada Euler (lihat tabel validasi terhadap solusi eksak di notebook).
- Model logistik mengasumsikan laju relatif pertumbuhan menurun sejak awal, sedangkan data memuncak di 1964, sehingga RMSE tidak nol.
- Nilai setelah 2023 adalah ekstrapolasi kurva, bukan proyeksi demografi resmi. `K` adalah hasil pencocokan kurva, bukan estimasi daya dukung bumi.

## Deploy ke Streamlit Community Cloud

### 1. Push ke GitHub
```bash
git init
git add .
git commit -m "TA-10: simulasi RK4 populasi dunia"
git branch -M main
git remote add origin https://github.com/FlintRaiden/Simulasi-RK4-Populasi-Dunia.git
git push -u origin main
```
Buat dulu repositori kosong di GitHub (nama bebas, sesuaikan URL di atas). Pastikan `model_params.json` dan `World_Population_Growth.csv` ikut ter-push; keduanya dibaca oleh `app.py`.

### 2. Deploy
1. Buka [share.streamlit.io](https://share.streamlit.io), login dengan GitHub, lalu **Create app** -> **Deploy a public app from GitHub**.
2. Isi **Repository** (repo di atas), **Branch** `main`, dan **Main file path** `app.py`.
3. Buka **Advanced settings**, pilih **Python 3.12**, lalu **Deploy**.

Setelah build selesai, aplikasi mendapat alamat `https://<nama-app>.streamlit.app`. Setiap `git push` ke `main` memperbarui aplikasi otomatis.
