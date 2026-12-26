import streamlit as st

from src import state
from src.config import TARGET_COLUMN
from src.data_processing import CleaningReport
from src.ui import apply_base_style, describe_source

st.set_page_config(
    page_title="Analisis Efisiensi Pembelajaran",
    layout="wide",
    initial_sidebar_state="expanded",
)


def show_quality_report(report: CleaningReport) -> None:
    with st.expander("Kualitas Data", expanded=report.removed_rows > 0):
        col1, col2, col3 = st.columns(3)
        col1.metric("Baris di File", report.total_rows, border=True)
        col2.metric("Baris Dipakai", report.valid_rows, border=True)
        col3.metric("Baris Dikeluarkan", report.removed_rows, border=True)

        if report.removed_rows:
            numbers = ", ".join(map(str, report.removed_row_numbers))
            st.markdown(f"""
            - Nilai kosong: {report.missing_rows}
            - Bukan angka: {report.non_numeric_rows}
            - Tak hingga: {report.infinite_rows}
            - Angka terlalu besar: {report.out_of_range_rows}
            - Baris data yang dikeluarkan, paling banyak sepuluh pertama: {numbers}
            """)
        if report.possible_duplicates:
            st.info(
                f"Ada {report.possible_duplicates} baris yang isinya sama dengan baris lain. "
                "Semuanya tetap dipakai, karena tanpa nomor identitas tidak bisa dipastikan "
                "apakah itu salah input atau mahasiswa yang berbeda."
            )
        if report.negative_rows:
            st.warning(
                f"Ada {report.negative_rows} baris bernilai negatif. Baris tersebut tetap "
                "dipakai, silakan periksa kebenarannya."
            )


apply_base_style()

st.title("Analisis Efisiensi Pembelajaran Hibrida")
st.markdown(
    "Aplikasi ini memakai regresi linier dan aljabar linier untuk melihat hubungan "
    "antara jam pembelajaran dan nilai akhir mahasiswa."
)
st.divider()

sample_error = state.ensure_dataset(st.session_state)
if sample_error:
    st.error(sample_error)

st.sidebar.header("Konfigurasi Data")
uploaded_file = st.sidebar.file_uploader(
    "Unggah file dataset CSV",
    type=["csv"],
    key=f"upload_{st.session_state['uploader_key']}",
)
st.sidebar.caption(
    "Jangan unggah nama, NIM, atau data pribadi lain. Aplikasi ini tidak memakai login."
)

if uploaded_file is None:
    state.clear_upload(st.session_state)
else:
    upload_error = state.apply_upload(
        st.session_state, uploaded_file.name, uploaded_file.getvalue()
    )
    if upload_error:
        st.error(f"{upload_error} Dataset aktif tidak berubah.")
    else:
        st.sidebar.success("Data berhasil diunggah.")

dataset = st.session_state["dataset"]
if dataset is None:
    st.warning("Silakan unggah dataset yang valid untuk memulai analisis.")
    st.stop()

if dataset.source == "upload":
    st.sidebar.button(
        "Gunakan data sampel", on_click=state.use_sample, args=(st.session_state,)
    )

st.subheader("Ikhtisar Dataset")
st.caption(describe_source(dataset))
scores = dataset.frame[TARGET_COLUMN]
col1, col2, col3, col4 = st.columns(4)
col1.metric("Jumlah Observasi", len(scores), border=True)
col2.metric("Rata-rata Nilai Akhir", f"{scores.mean():.2f}", border=True)
col3.metric("Nilai Maksimum", f"{scores.max():g}", border=True)
col4.metric("Nilai Minimum", f"{scores.min():g}", border=True)

show_quality_report(dataset.report)

with st.expander("Panduan Navigasi Aplikasi", expanded=True):
    st.markdown("""
    Pilih halaman dari menu di sisi kiri:

    - **Eksplorasi Data**: Distribusi, hubungan, dan korelasi antar variabel.
    - **Model Regresi**: Metrik evaluasi, persamaan, dan residual.
    - **Aljabar Linier**: Representasi matriks dan perhitungan koefisien.
    - **Prediksi**: Perkiraan nilai akhir dari jam belajar yang Anda masukkan.

    *Catatan: hasil analisis menunjukkan keterkaitan, bukan bukti sebab-akibat.*
    """)
