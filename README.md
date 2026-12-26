### Analisis Efisiensi Pembelajaran Hibrida

Aplikasi Streamlit untuk melihat hubungan antara jam tatap muka, jam online, dan nilai akhir mahasiswa. Analisisnya memakai regresi linier dan aljabar linier.

---

#### Fitur

- Eksplorasi data: pratinjau, statistik deskriptif, korelasi, grafik hubungan, dan distribusi.
- Model regresi: evaluasi leave-one-out, persamaan regresi, VIF, grafik prediksi, dan residual.
- Aljabar linier: matriks desain, vektor target, koefisien dari invers semu, rank, dan condition number.
- Prediksi nilai akhir dengan peringatan jika input jauh dari data.
- Unggah CSV sendiri, lengkap dengan laporan kualitas data.

---

#### Struktur Repositori

```text
Analitik/
├── app.py                      # Halaman utama dan unggah data
├── pages/                      # Empat halaman analisis
├── src/
│   ├── config.py               # Nama kolom dan batas aplikasi
│   ├── data_processing.py      # Validasi dan pembersihan CSV
│   ├── state.py                # Aturan pergantian dataset aktif
│   ├── modeling.py             # Regresi dan evaluasi
│   ├── linear_algebra.py       # Perhitungan matriks
│   ├── visualization.py        # Grafik
│   └── ui.py                   # Tampilan bersama antar halaman
├── tests/                      # Test unit dan test halaman
├── data/sample_data.csv        # Data sampel, 27 observasi
├── .github/workflows/ci.yml    # Pemeriksaan otomatis
├── .streamlit/config.toml      # Konfigurasi Streamlit
├── constraints.txt             # Versi dependensi yang sudah diuji
├── requirements.txt            # Rentang dependensi aplikasi
└── requirements-dev.txt        # Alat pengujian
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

pip install -r requirements.txt -c constraints.txt
streamlit run app.py
```

Di Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt -c constraints.txt
streamlit run app.py
```

Jika PowerShell menolak menjalankan skrip, izinkan hanya untuk sesi yang sedang berjalan dengan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, lalu ulangi aktivasi.

Setelah itu buka `http://localhost:8501` di browser.

---

#### Format CSV

```text
Jam Tatap Muka,Jam Online,Nilai Akhir
10,15,80
12,14,85
```

- File harus berupa UTF-8 dengan koma sebagai pemisah kolom dan titik sebagai pemisah desimal.
- Nama ketiga kolom harus sama persis. Kolom tambahan boleh ada dan ikut tampil di pratinjau.
- Batasnya 10 MB, 100.000 baris, dan 50 kolom.
- File ditolak jika nama kolom ganda, ada baris dengan nilai lebih banyak daripada jumlah kolom, atau struktur tanda kutipnya rusak.
- Jika unggahan ditolak, dataset sebelumnya tetap aktif.

---

#### Pembersihan Data

Baris dikeluarkan jika salah satu dari tiga kolom wajib kosong, bukan angka, tak hingga, atau lebih besar dari satu miliar. Jumlah tiap kategori tampil di bagian Kualitas Data.

Baris yang isinya sama tidak dihapus. Dua mahasiswa bisa saja punya angka yang sama persis, dan tanpa nomor identitas hal itu tidak bisa dibedakan dari salah input. Aplikasi hanya melaporkan jumlahnya.

Nilai negatif diberi peringatan tetapi tetap dipakai. Aplikasi tidak menetapkan rentang nilai seperti 0 sampai 100.

---

#### Metode dan Keterbatasan

- Model memakai regresi linier berganda dengan seluruh data aktif.
- Evaluasi memakai leave-one-out, sehingga tidak bergantung pada pembagian data secara acak. Butuh minimal 6 observasi.
- Di bawah 20 observasi muncul peringatan. Angka ini patokan umum sepuluh observasi per variabel bebas, bukan jaminan keandalan.
- Prediksi butuh minimal 5 observasi dan tidak disertai interval ketidakpastian.
- Jika nilai akhir semua sama, R-Squared tidak ditampilkan.
- Hasilnya menunjukkan keterkaitan, bukan sebab-akibat. Faktor lain seperti kemampuan awal mahasiswa tidak diukur.
- Pada data sampel, jam tatap muka dan jam online berkorelasi negatif kuat, jadi koefisien masing-masing perlu ditafsirkan dengan hati-hati.

---

#### Pengujian

```bash
pip install -r requirements.txt -r requirements-dev.txt -c constraints.txt
pytest --cov=src
ruff check .
ruff format --check .
mypy app.py src
mypy pages/*.py
pip-audit -r constraints.txt --no-deps --ignore-vuln CVE-2026-137940
```

CVE yang dikecualikan adalah celah pada fungsi `ImageMath` milik pillow yang belum punya rilis perbaikan saat pemeriksaan terakhir. Aplikasi ini hanya menerima CSV dan tidak memanggil fungsi tersebut.

---

#### Deploy di Streamlit Community Cloud

Pilih Python 3.11 atau lebih baru di Advanced settings. Community Cloud memasang paket dari `requirements.txt`, yang ditulis sebagai rentang supaya cocok dengan beberapa versi Python.

---

#### Keamanan dan Privasi

Aplikasi tidak memakai login. Jangan unggah nama, NIM, atau data pribadi lain ke deployment publik. Data unggahan disimpan di memori sesi server selama sesi berlangsung dan tidak ditulis ke file oleh kode aplikasi.

---

#### Catatan Browser

Saat sebuah subhalaman dibuka langsung atau di-refresh, console browser menampilkan 404 untuk `_stcore/health` dan `_stcore/host-config`. Perilaku ini juga muncul pada aplikasi Streamlit kosong dan halaman tetap berjalan normal. Sesi baru juga kembali memakai data sampel.
