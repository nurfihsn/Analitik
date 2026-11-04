import streamlit as st

_BASE_CSS = """
<style>
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }
    div[data-testid="metric-container"],
    div[data-testid="stMetric"] {
        background-color: rgba(128, 128, 128, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.3);
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .prediction-card { background-color: #f0fdf4; border: 1px solid #bbf7d0; padding: 2rem; border-radius: 8px; text-align: center; }
</style>
"""


def apply_base_style() -> None:
    st.markdown(_BASE_CSS, unsafe_allow_html=True)
