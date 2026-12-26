import tomllib
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.config import MAX_UPLOAD_BYTES
from src.state import apply_upload, init_state

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["app.py", *sorted(str(p.relative_to(ROOT)) for p in ROOT.glob("pages/*.py"))]


def run_page(page: str, data: bytes | None = None) -> AppTest:
    app = AppTest.from_file(str(ROOT / page), default_timeout=60)
    if data is not None:
        session: dict = {}
        init_state(session)
        assert apply_upload(session, "uji.csv", data) is None
        for key, value in session.items():
            app.session_state[key] = value
    return app.run()


def small_csv(rows: int, score: str = "8{}") -> bytes:
    lines = [f"{i},{(i * 3) % 7},{score.format(i % 10)}" for i in range(rows)]
    return "\n".join(["Jam Tatap Muka,Jam Online,Nilai Akhir", *lines]).encode()


@pytest.mark.parametrize("page", PAGES)
def test_page_renders_with_sample_data(page):
    app = run_page(page)

    assert not app.exception
    assert not app.error


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("data", [small_csv(1), small_csv(5), small_csv(12, "80")])
def test_page_handles_small_and_constant_data(page, data):
    assert not run_page(page, data).exception


def test_prediction_form_returns_result():
    app = run_page("pages/4_prediksi.py")

    app.button[0].click().run()

    assert not app.exception
    assert any("Estimasi Nilai Akhir" in block.value for block in app.markdown)


def test_return_to_sample_button():
    app = run_page("app.py", small_csv(8))
    assert app.metric[0].value == "8"

    app.button[0].click().run()

    assert app.session_state["dataset"].source == "sample"
    assert app.metric[0].value == "27"


def test_upload_limit_matches_streamlit_config():
    config = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text())

    assert config["server"]["maxUploadSize"] * 1024 * 1024 == MAX_UPLOAD_BYTES
