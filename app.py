import logging
from pathlib import Path

import pandas as pd
import streamlit as st

from src.data_processing import validate_schema, clean_data
from src.ui import apply_base_style

logger = logging.getLogger(__name__)
SAMPLE_PATH = Path(__file__).parent / "data" / "sample_data.csv"

st.set_page_config(
    page_title="Analisis Efisiensi Pembelajaran",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_base_style()

st.title("Analisis Efisiensi Pembelajaran Hibrida")
st.markdown("Aplikasi ini menerapkan pemodelan regresi linier dan aljabar linier untuk menganalisis hubungan antara jam pembelajaran dengan nilai akhir mahasiswa secara komprehensif.")
st.divider()

st.sidebar.header("Konfigurasi Data")
uploaded_file = st.sidebar.file_uploader("Unggah file dataset CSV", type=["csv"])

def load_default_data():
    sample_df, _ = clean_data(pd.read_csv(SAMPLE_PATH))
    return sample_df

if "df" not in st.session_state:
    st.session_state.df = None
if "df_source" not in st.session_state:
    st.session_state.df_source = None

if uploaded_file is not None:
    try:
        raw_df = pd.read_csv(uploaded_file)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError):
        st.error("Terjadi kesalahan saat membaca file CSV. Pastikan format file benar.")
        st.session_state.df = None
    except Exception:
        logger.exception("Gagal membaca file CSV yang diunggah")
        st.error("File CSV tidak dapat diproses. Pastikan format file benar.")
        st.session_state.df = None
    else:
        is_valid, missing_cols = validate_schema(raw_df)

        if not is_valid:
            st.error(f"Dataset tidak valid. Kolom yang hilang: {', '.join(missing_cols)}")
            st.session_state.df = None
        else:
            cleaned_df, stats = clean_data(raw_df)

            if cleaned_df.empty:
                st.error("Dataset tidak memiliki baris yang valid setelah pembersihan.")
                st.session_state.df = None
            else:
                st.session_state.df = cleaned_df
                st.session_state.df_source = "upload"
                st.sidebar.success("Data berhasil diunggah dan dibersihkan.")

                if stats["missing_removed"] > 0 or stats["duplicates_removed"] > 0:
                    st.sidebar.info(
                        f"Pembersihan otomatis:\n"
                        f"- Baris kosong dihapus: {stats['missing_removed']}\n"
                        f"- Duplikat dihapus: {stats['duplicates_removed']}"
                    )
elif st.session_state.df_source == "upload" and st.session_state.df is not None:
    # Widget unggah hanya ada di halaman ini, sehingga statusnya hilang saat berpindah halaman.
    st.sidebar.info("Menggunakan dataset yang diunggah sebelumnya.")
    if st.sidebar.button("Gunakan data sampel"):
        st.session_state.df = load_default_data()
        st.session_state.df_source = "sample"
        st.rerun()
else:
    st.sidebar.info("Menggunakan data sampel bawaan sistem.")
    st.session_state.df = load_default_data()
    st.session_state.df_source = "sample"

if st.session_state.df is not None:
    df = st.session_state.df
    st.subheader("Ikhtisar Dataset")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Jumlah Observasi", df.shape[0])
    col2.metric("Rata-rata Nilai Akhir", f"{df['Nilai Akhir'].mean():.2f}")
    col3.metric("Nilai Maksimum", df['Nilai Akhir'].max())
    col4.metric("Nilai Minimum", df['Nilai Akhir'].min())
    
    st.write("")
    with st.expander("Panduan Navigasi Aplikasi", expanded=True):
        st.markdown("""
        Gunakan menu di bilah sisi untuk melakukan eksplorasi lebih lanjut:
        - **Eksplorasi Data**: Analisis distribusi dan korelasi antar variabel.
        - **Model Regresi**: Evaluasi kinerja model regresi linier secara statistik.
        - **Aljabar Linier**: Memahami representasi matriks dan perhitungan algoritma.
        - **Prediksi**: Memasukkan data baru untuk memperkirakan nilai akhir.
        
        *Catatan: Jika dataset yang digunakan berskala kecil, hasil analisis bersifat eksploratori.*
        """)
else:
    st.warning("Silakan unggah dataset yang valid untuk memulai analisis.")