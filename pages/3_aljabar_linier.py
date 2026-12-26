import streamlit as st

from src.config import FEATURE_COLUMNS, TARGET_COLUMN
from src.linear_algebra import (
    compute_coefficients_pinv,
    compute_design_matrix,
    format_matrix_latex,
    matrix_diagnostics,
)
from src.ui import apply_base_style, require_dataset

st.set_page_config(page_title="Aljabar Linier", layout="wide")
apply_base_style()
st.title("Aljabar Linier")
st.markdown("Regresi linier berganda dapat ditulis dalam notasi matriks.")

st.latex(r"y = X\beta + \epsilon")
st.markdown("""
- **y**: Vektor target
- **X**: Matriks Desain
- **β**: Vektor koefisien
- **ε**: Vektor residu
""")

df = require_dataset().frame
X_design = compute_design_matrix(df[FEATURE_COLUMNS])
y_series = df[TARGET_COLUMN]
beta = compute_coefficients_pinv(X_design, y_series)

st.divider()
st.subheader("Representasi Matriks Dataset")

col1, col2 = st.columns(2)
with col1:
    st.markdown("**Matriks Desain X**")
    st.latex(format_matrix_latex(X_design, max_rows=5, name="X"))
with col2:
    st.markdown("**Vektor Target y**")
    target = y_series.to_numpy().reshape(-1, 1)
    st.latex(format_matrix_latex(target, max_rows=5, name="y"))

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

rank, condition = matrix_diagnostics(X_design)
st.caption(f"Rank matriks desain {rank} dari {X_design.shape[1]} kolom.")
if rank < X_design.shape[1]:
    st.warning(
        "Kolom matriks saling bergantung, sehingga koefisien tidak unik. Hasil di atas "
        "adalah solusi dengan norma terkecil."
    )
else:
    st.caption(f"Condition number {condition:,.0f}.")
