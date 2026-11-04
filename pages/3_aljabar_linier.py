import streamlit as st
from src.modeling import FEATURE_COLUMNS, TARGET_COLUMN
from src.ui import apply_base_style
from src.linear_algebra import (
    compute_design_matrix,
    compute_coefficients_pinv,
    format_matrix_latex,
)

st.set_page_config(page_title="Aljabar Linier", layout="wide")

apply_base_style()

st.title("Aljabar Linier")
st.markdown("Regresi linier berganda dapat ditulis dalam notasi matriks.")

with st.container():
    st.latex(r"y = X\beta + \epsilon")
    st.markdown("""
    - **y**: Vektor target
    - **X**: Matriks Desain
    - **β**: Vektor koefisien
    - **ε**: Vektor residu
    """)

if "df" not in st.session_state or st.session_state.df is None:
    st.warning("Unggah data di halaman utama dulu untuk melihat perhitungan matriks.")
else:
    df = st.session_state.df
    X_df = df[FEATURE_COLUMNS]
    y_series = df[TARGET_COLUMN]

    X_design = compute_design_matrix(X_df)
    beta = compute_coefficients_pinv(X_design, y_series)

    st.divider()
    st.subheader("Representasi Matriks Dataset")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Matriks Desain X**")
        st.latex(format_matrix_latex(X_design, max_rows=5, name="X"))

    with col2:
        st.markdown("**Vektor Target y**")
        st.latex(
            format_matrix_latex(
                y_series.to_numpy().reshape(-1, 1), max_rows=5, name="y"
            )
        )

    st.divider()
    st.subheader("Penyelesaian Least Squares")

    col_theory, col_result = st.columns(2)
    with col_theory:
        st.markdown(
            "Penyelesaian dengan **Invers Semu Moore-Penrose** untuk stabilitas komputasi:"
        )
        st.latex(r"\beta = X^+ y")
    with col_result:
        st.markdown("**Hasil Perhitungan Koefisien:**")
        st.latex(format_matrix_latex(beta.reshape(-1, 1), max_rows=3, name=r"\beta"))
