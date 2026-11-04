### Analisis Efisiensi Pembelajaran Hibrida

Aplikasi analitik berbasis Streamlit untuk memodelkan hubungan antara jam pembelajaran tatap muka dan daring terhadap nilai akhir mahasiswa menggunakan Regresi Linier dan Aljabar Linier.

---

#### Struktur Repositori

```text
project/
├── app.py                      # Halaman utama aplikasi
├── pages/                      # Antarmuka multi halaman
│   ├── 1_eksplorasi_data.py
│   ├── 2_model_regresi.py
│   ├── 3_aljabar_linier.py
│   └── 4_prediksi.py
├── src/                        # Lapisan logika dan matematika
│   ├── data_processing.py
│   ├── linear_algebra.py
│   ├── modeling.py
│   ├── ui.py
│   └── visualization.py
├── tests/                      # Unit testing
│   ├── test_data_processing.py
│   ├── test_linear_algebra.py
│   └── test_modeling.py
├── data/                       # Dataset sampel (sample_data.csv)
├── .devcontainer/              # Konfigurasi container development
├── .streamlit/config.toml      # Batas ukuran unggahan
├── requirements.txt            # Dependensi utama aplikasi
└── requirements-dev.txt        # Dependensi khusus untuk pengujian

```

---

#### Cara Menjalankan Aplikasi

Pastikan perangkat Anda menggunakan Python 3.11 atau yang lebih baru.

```bash
# Clone dan navigate
git clone https://github.com/nurfihsn/Analitik.git
cd Analitik

# Setup environment (Linux/macOS)
python -m venv venv
venv\Scripts\Activate.ps1

# Menginstal semua dependensi
pip install -r requirements.txt

# Menjalankan server aplikasi
streamlit run app.py

```

Pada Windows PowerShell, ganti perintah aktivasi environment dengan:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

Jika PowerShell menolak menjalankan skrip, izinkan hanya untuk sesi yang sedang berjalan dengan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, lalu ulangi aktivasi. Pada Command Prompt, gunakan `venv\Scripts\activate.bat`.

Aplikasi dapat diakses melalui peramban web pada alamat `http://localhost:8501`.

---

#### Menjalankan Pengujian

Untuk memverifikasi keakuratan perhitungan aljabar linier dan logika validasi data, jalankan rangkaian unit tests:

```bash
# Menginstal pustaka untuk pengujian (dependensi aplikasi harus sudah terpasang)
pip install -r requirements-dev.txt

# Mengeksekusi pengujian
pytest
```

Deploy di Streamlit Community Cloud: pilih versi Python di "Advanced settings" (3.12 direkomendasikan). Versi dependensi di `requirements.txt` sengaja berupa rentang agar tersedia paket siap pakai (wheel) untuk Python 3.12 maupun 3.14.

Batas operasional yang perlu diketahui:

- Berkas CSV unggahan dibatasi 10 MB (`.streamlit/config.toml`).
- Evaluasi model memerlukan minimal 6 baris data valid, prediksi minimal 5 baris.
- Baris duplikat dihapus otomatis karena dataset tidak memiliki kolom identitas mahasiswa.
- Pemisah kolom CSV yang didukung adalah koma.
