import streamlit as st

from src.state import Dataset, ensure_dataset

_BASE_CSS = """
<style>
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }
    .prediction-card { background-color: #f0fdf4; border: 1px solid #bbf7d0; padding: 2rem; border-radius: 8px; text-align: center; }
</style>
"""


def apply_base_style() -> None:
    st.markdown(_BASE_CSS, unsafe_allow_html=True)


def describe_source(dataset: Dataset) -> str:
    label = "data sampel" if dataset.source == "sample" else "data unggahan"
    return f"Sumber: {label}, {dataset.report.valid_rows} observasi."


def require_dataset() -> Dataset:
    """Ambil dataset aktif untuk halaman analisis, atau hentikan halaman."""
    error = ensure_dataset(st.session_state)
    if error:
        st.error(error)
        st.stop()
    dataset = st.session_state["dataset"]
    st.caption(describe_source(dataset))
    return dataset
