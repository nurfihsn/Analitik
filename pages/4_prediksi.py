import pandas as pd
import streamlit as st

from src.config import FEATURE_COLUMNS, MIN_ROWS_PREDICTION
from src.modeling import fit_model, is_unusual_combination
from src.ui import apply_base_style, require_dataset

st.set_page_config(page_title="Prediksi", layout="wide")
apply_base_style()
st.title("Prediksi Nilai Akhir")

df = require_dataset().frame

if len(df) < MIN_ROWS_PREDICTION:
    st.error(f"Prediksi memerlukan minimal {MIN_ROWS_PREDICTION} baris data.")
    st.stop()

model = fit_model(df)
st.markdown(
    "Masukkan jam tatap muka dan jam online untuk melihat perkiraan nilai akhir."
)

with st.form("prediction_form"):
    values, bounds = [], []
    for column, name in zip(
        st.columns(len(FEATURE_COLUMNS)), FEATURE_COLUMNS, strict=True
    ):
        low, high = float(df[name].min()), float(df[name].max())
        bounds.append((low, high))
        with column:
            values.append(
                st.number_input(
                    name,
                    min_value=min(0.0, low),
                    value=float(df[name].median()),
                    help=f"Rentang data: {low:g} sampai {high:g}",
                )
            )
    submitted = st.form_submit_button("Hitung Prediksi", type="primary")

if submitted:
    if any(
        not low <= value <= high
        for value, (low, high) in zip(values, bounds, strict=True)
    ):
        st.warning(
            "Nilai yang Anda masukkan berada di luar rentang data. Hasil prediksi bisa "
            "kurang akurat."
        )
    elif is_unusual_combination(df, values):
        st.warning(
            "Masing-masing nilai masih dalam rentang, tetapi kombinasinya jauh dari data "
            "yang ada. Hasil prediksi bisa kurang akurat."
        )

    prediction = model.predict(pd.DataFrame([values], columns=FEATURE_COLUMNS))[0]
    st.markdown(
        f"""
        <div class="prediction-card">
            <h3 style="margin-bottom:0; color:#166534;">Estimasi Nilai Akhir</h3>
            <h1 style="font-size: 3rem; margin-top:0; color:#15803d;">{prediction:.2f}</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )
