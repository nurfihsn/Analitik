import streamlit as st

from src.config import FEATURE_COLUMNS, REQUIRED_COLUMNS, TARGET_COLUMN
from src.data_processing import get_correlation_matrix
from src.ui import apply_base_style, require_dataset
from src.visualization import (
    plot_correlation_heatmap,
    plot_distribution,
    plot_relationship,
)

st.set_page_config(page_title="Eksplorasi Data", layout="wide")
apply_base_style()
st.title("Eksplorasi Data")

df = require_dataset().frame

st.subheader("Pratinjau Dataset")
st.dataframe(df, width="stretch", height=250)

tab_stats, tab_corr, tab_relation = st.tabs(
    ["Statistik Deskriptif", "Korelasi Variabel", "Hubungan dengan Nilai"]
)
with tab_stats:
    st.dataframe(df[REQUIRED_COLUMNS].describe(), width="stretch")
with tab_corr:
    st.pyplot(plot_correlation_heatmap(get_correlation_matrix(df)))
    st.caption("Korelasi menunjukkan keterkaitan linier, bukan sebab-akibat.")
with tab_relation:
    for column, feature in zip(
        st.columns(len(FEATURE_COLUMNS)), FEATURE_COLUMNS, strict=True
    ):
        with column:
            st.pyplot(plot_relationship(df, feature, TARGET_COLUMN))

st.divider()
st.subheader("Analisis Distribusi")

col_select, col_plot = st.columns([1, 2])
with col_select:
    feature_to_plot = st.selectbox(
        "Pilih variabel untuk melihat distribusi:", REQUIRED_COLUMNS
    )
with col_plot:
    st.pyplot(plot_distribution(df, feature_to_plot))
