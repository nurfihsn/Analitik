### Analisis Efisiensi Pembelajaran Hibrida

Aplikasi Streamlit untuk melihat hubungan antara jam tatap muka, jam online, dan nilai akhir mahasiswa. Analisisnya memakai regresi linier dan aljabar linier.

---

#### Struktur Repositori

```text
Analitik/
├── app.py                      # Halaman utama aplikasi
├── pages/                      # Halaman tambahan
│   ├── 1_eksplorasi_data.py
│   ├── 2_model_regresi.py
│   ├── 3_aljabar_linier.py
│   └── 4_prediksi.py
├── src/                        # Logika data, model, dan visualisasi
│   ├── data_processing.py
│   ├── linear_algebra.py
│   ├── modeling.py
│   ├── ui.py
│   └── visualization.py
├── tests/                      # Unit test
│   ├── test_data_processing.py
│   ├── test_linear_algebra.py
│   └── test_modeling.py
├── data/                       # Dataset sampel, sample_data.csv
├── .devcontainer/              # Konfigurasi dev container
├── .streamlit/config.toml      # Batas ukuran unggahan
├── requirements.txt            # Dependensi aplikasi
└── requirements-dev.txt        # Dependensi untuk pengujian
```

---

#### Menjalankan Aplikasi

Gunakan Python 3.11 atau yang lebih baru.

Di Linux atau macOS:

```bash
git clone https://github.com/nurfihsn/Analitik.git
cd Analitik

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Di Windows PowerShell, aktifkan environment dengan perintah ini:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Jika PowerShell menolak menjalankan skrip, izinkan hanya untuk sesi yang sedang berjalan dengan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, lalu ulangi aktivasi. Di Command Prompt, pakai `venv\Scripts\activate.bat`.

Setelah itu buka `http://localhost:8501` dibrowser.

---

#### Menjalankan Pengujian

Instal dependensi aplikasi lebih dulu, lalu dependensi pengujian:

```bash
pip install -r requirements-dev.txt
pytest
```

---

#### Deploy di Streamlit Community Cloud

Pilih versi Python di Advanced settings, minimal 3.11. Versi di `requirements.txt` sengaja ditulis sebagai rentang supaya pip memilih paket yang tersedia untuk versi Python yang dipakai.

---

#### Format Data dan Batasan

- File CSV harus punya kolom `Jam Tatap Muka`, `Jam Online`, dan `Nilai Akhir`, dengan koma sebagai pemisah.
- Ukuran file unggahan dibatasi 10 MB, sesuai `.streamlit/config.toml`.
- Baris yang kosong, tidak berupa angka, atau bernilai tak hingga dihapus otomatis.
- Baris yang sama persis dianggap duplikat dan dihapus. Dua observasi dengan nilai identik hanya dihitung satu kali.
- Evaluasi model butuh minimal 6 baris data valid, dan prediksi butuh minimal 5 baris.
