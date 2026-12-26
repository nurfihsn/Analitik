"""Kontrak data dan batas operasional yang dipakai di seluruh aplikasi."""

FEATURE_COLUMNS = ["Jam Tatap Muka", "Jam Online"]
TARGET_COLUMN = "Nilai Akhir"
REQUIRED_COLUMNS = FEATURE_COLUMNS + [TARGET_COLUMN]

# Harus sama dengan maxUploadSize pada .streamlit/config.toml.
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_ROWS = 100_000
MAX_COLUMNS = 50
# Angka di atas batas ini dianggap salah input dan bisa merusak ketelitian perhitungan.
MAX_ABS_VALUE = 1e9

MIN_ROWS_PREDICTION = 5
MIN_ROWS_EVALUATION = 6
# Patokan umum sekitar 10 observasi per variabel bebas. Ini bukan jaminan keandalan.
ROWS_FOR_STABLE_EVALUATION = 10 * len(FEATURE_COLUMNS)
# Patokan umum untuk multikolinearitas yang perlu diperhatikan.
HIGH_VIF = 5.0
