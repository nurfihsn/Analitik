"""Aturan pergantian dataset aktif, dipisahkan dari Streamlit agar mudah diuji."""

import hashlib
import logging
from collections.abc import MutableMapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from src.data_processing import CleaningReport, DataError, clean_data, load_csv

logger = logging.getLogger(__name__)
SAMPLE_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_data.csv"

State = MutableMapping[Any, Any]


@dataclass(frozen=True)
class Dataset:
    frame: pd.DataFrame
    report: CleaningReport
    source: str
    name: str


def build_dataset(data: bytes, source: str, name: str) -> Dataset:
    frame, report = clean_data(load_csv(data))
    if frame.empty:
        raise DataError("Dataset tidak memiliki baris yang valid.")
    return Dataset(frame, report, source, name)


def init_state(state: State) -> None:
    state.setdefault("dataset", None)
    state.setdefault("upload_digest", None)
    state.setdefault("upload_error", None)
    state.setdefault("uploader_key", 0)


def ensure_dataset(state: State, sample_path: Path = SAMPLE_PATH) -> str | None:
    """Muat data sampel hanya jika sesi belum punya dataset."""
    init_state(state)
    if state["dataset"] is not None:
        return None
    try:
        state["dataset"] = build_dataset(
            sample_path.read_bytes(), "sample", sample_path.name
        )
    except (OSError, DataError):
        logger.exception("Data sampel tidak dapat dimuat")
        return "Data sampel tidak dapat dimuat. Silakan unggah file CSV."
    return None


def apply_upload(state: State, name: str, data: bytes) -> str | None:
    """Ganti dataset hanya jika unggahan valid. Kembalikan pesan error bila gagal."""
    init_state(state)
    digest = hashlib.sha256(data).hexdigest()
    if digest == state["upload_digest"]:
        return state["upload_error"]

    error = None
    try:
        state["dataset"] = build_dataset(data, "upload", name)
    except DataError as problem:
        error = str(problem)
    except Exception:
        logger.exception("Gagal memproses file CSV yang diunggah")
        error = "File CSV tidak dapat diproses."
    state["upload_digest"] = digest
    state["upload_error"] = error
    return error


def clear_upload(state: State) -> None:
    """Dipanggil saat widget unggah kosong. Dataset aktif sengaja tidak diubah."""
    state["upload_digest"] = None
    state["upload_error"] = None


def use_sample(state: State) -> None:
    init_state(state)
    state["dataset"] = None
    clear_upload(state)
    # Key baru membuat widget unggah kosong lagi.
    state["uploader_key"] += 1
    ensure_dataset(state)
