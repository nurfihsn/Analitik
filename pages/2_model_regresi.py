import streamlit as st

from src.config import (
    FEATURE_COLUMNS,
    HIGH_VIF,
    MIN_ROWS_EVALUATION,
    ROWS_FOR_STABLE_EVALUATION,
    TARGET_COLUMN,
)
from src.modeling import (
    Evaluation,
    describe_effect,
    evaluate_leave_one_out,
    fit_model,
    format_equation,
    variance_inflation,
)
from src.ui import apply_base_style, require_dataset
from src.visualization import plot_actual_vs_predicted, plot_residuals

st.set_page_config(page_title="Model Regresi", layout="wide")
apply_base_style()
st.title("Hasil Analisis Regresi Linier")

df = require_dataset().frame

if len(df) < MIN_ROWS_EVALUATION:
    st.error(f"Evaluasi model memerlukan minimal {MIN_ROWS_EVALUATION} baris data.")
    st.stop()

model = fit_model(df)

st.subheader("Metrik Evaluasi Model")
evaluation: Evaluation | None = None
try:
    evaluation = evaluate_leave_one_out(df)
except ValueError as error:
    st.warning(str(error))

if evaluation:
    st.caption(
        f"Leave-one-out pada {evaluation.rows} observasi: setiap nilai diprediksi oleh "
        "model yang dilatih tanpa observasi tersebut."
    )
    col1, col2, col3, col4 = st.columns(4)
    r2 = "Tidak terdefinisi" if evaluation.r2 is None else f"{evaluation.r2:.4f}"
    col1.metric("R-Squared", r2, border=True)
    col2.metric("Mean Absolute Error", f"{evaluation.mae:.2f}", border=True)
    col3.metric("Root Mean Squared Error", f"{evaluation.rmse:.2f}", border=True)
    col4.metric("Mean Squared Error", f"{evaluation.mse:.2f}", border=True)

    if evaluation.r2 is None:
        st.warning("Semua nilai akhir sama, jadi R-Squared tidak dapat dihitung.")
    elif evaluation.r2 < 0:
        st.warning(
            "R-Squared negatif berarti model lebih buruk daripada sekadar menebak rata-rata."
        )
    if evaluation.rows < ROWS_FOR_STABLE_EVALUATION:
        st.warning(
            f"Data kurang dari {ROWS_FOR_STABLE_EVALUATION} observasi. Anggap angka "
            "evaluasi sebagai gambaran awal yang bisa banyak berubah."
        )

st.divider()
col_eq, col_viz = st.columns([1, 1.2])

with col_eq:
    st.subheader("Persamaan Regresi")
    st.caption("Dilatih dengan seluruh data, sama dengan halaman Aljabar Linier.")
    st.code(format_equation(model), language="text", wrap_lines=True)

    vif = variance_inflation(df)
    if vif is None:
        st.warning(
            "Salah satu variabel jam nilainya selalu sama, jadi koefisiennya tidak bermakna."
        )
    elif vif > HIGH_VIF:
        st.warning(
            f"Jam tatap muka dan jam online saling berkaitan kuat, VIF {vif:.1f}. "
            "Koefisien masing-masing sulit ditafsirkan terpisah."
        )
    else:
        st.caption(f"VIF antar variabel jam: {vif:.1f}.")

    with st.expander("Lihat Interpretasi Koefisien", expanded=True):
        lines = [
            f"- **Intersep {model.intercept_:.2f}**: perkiraan {TARGET_COLUMN} saat kedua "
            "jam bernilai nol. Kondisi ini bisa berada di luar data."
        ]
        lines += [
            f"- **{name} {coef:.2f}**: {describe_effect(coef, name.lower())}"
            for name, coef in zip(FEATURE_COLUMNS, model.coef_, strict=True)
        ]
        st.markdown("\n".join(lines))

with col_viz:
    st.subheader("Visualisasi Model")
    tab_fit, tab_residual = st.tabs(["Aktual dan Prediksi", "Residual"])
    with tab_fit:
        if evaluation:
            st.pyplot(plot_actual_vs_predicted(evaluation.actual, evaluation.predicted))
    with tab_residual:
        if evaluation:
            st.pyplot(
                plot_residuals(
                    evaluation.predicted, evaluation.actual - evaluation.predicted
                )
            )
            st.caption(
                "Pola melengkung atau melebar menandakan model linier kurang pas."
            )
