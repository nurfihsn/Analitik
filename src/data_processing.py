import csv
import io
from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.config import (
    MAX_ABS_VALUE,
    MAX_COLUMNS,
    MAX_ROWS,
    MAX_UPLOAD_BYTES,
    REQUIRED_COLUMNS,
)


class DataError(ValueError):
    """Kesalahan input dengan pesan yang aman ditampilkan kepada pengguna."""


@dataclass(frozen=True)
class CleaningReport:
    total_rows: int
    valid_rows: int
    missing_rows: int
    non_numeric_rows: int
    infinite_rows: int
    out_of_range_rows: int
    possible_duplicates: int
    negative_rows: int
    removed_row_numbers: tuple[int, ...]

    @property
    def removed_rows(self) -> int:
        return self.total_rows - self.valid_rows


def validate_schema(df: pd.DataFrame) -> tuple[bool, list[str]]:
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    return not missing, missing


def _inspect_csv(text: str) -> list[str]:
    """Periksa header dan bentuk baris sebelum pandas sempat menebak struktur file."""
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    header: list[str] = []
    data_rows = 0
    try:
        for row in reader:
            if not any(cell.strip() for cell in row):
                continue
            if not header:
                header = [cell.strip() for cell in row]
                if len(header) > MAX_COLUMNS:
                    raise DataError(f"Jumlah kolom melebihi batas {MAX_COLUMNS}.")
                continue
            data_rows += 1
            if data_rows > MAX_ROWS:
                raise DataError(f"Jumlah baris melebihi batas {MAX_ROWS:,}.")
            if any(cell.strip() for cell in row[len(header) :]):
                raise DataError(
                    f"Baris {reader.line_num} memiliki lebih banyak nilai daripada "
                    "jumlah kolom. Gunakan titik sebagai pemisah desimal."
                )
    except csv.Error as error:
        raise DataError("Struktur CSV rusak, periksa tanda kutipnya.") from error
    return header


def load_csv(data: bytes) -> pd.DataFrame:
    if len(data) > MAX_UPLOAD_BYTES:
        raise DataError("Ukuran file melebihi 10 MB.")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise DataError(
            "Simpan file dengan encoding UTF-8 lalu unggah lagi."
        ) from error
    if "\x00" in text:
        raise DataError("File bukan teks CSV yang valid.")

    header = _inspect_csv(text)
    if not header:
        raise DataError("File CSV kosong.")

    named = [name for name in header if name]
    duplicated = sorted({name for name in named if named.count(name) > 1})
    if duplicated:
        raise DataError(
            f"Nama kolom muncul lebih dari sekali: {', '.join(duplicated)}."
        )
    is_valid, missing = validate_schema(pd.DataFrame(columns=named))
    if not is_valid:
        raise DataError(
            f"Kolom yang hilang: {', '.join(missing)}. Nama kolom harus sama persis "
            "dan dipisahkan dengan koma."
        )

    try:
        frame = pd.read_csv(
            io.StringIO(text), index_col=False, usecols=range(len(header))
        )
    except (pd.errors.ParserError, pd.errors.EmptyDataError) as error:
        raise DataError("File CSV tidak dapat dibaca.") from error

    # Kolom tanpa nama boleh diabaikan hanya jika seluruh isinya kosong.
    keep = []
    for position, name in enumerate(header):
        if name:
            keep.append(position)
        elif position < frame.shape[1] and frame.iloc[:, position].notna().any():
            raise DataError(
                f"Kolom ke-{position + 1} berisi data tetapi tidak punya nama."
            )
    frame = frame.iloc[:, keep]
    frame.columns = [header[position] for position in keep]
    return frame


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    """Buang baris yang tidak bisa dihitung. Baris identik tetap dipertahankan."""
    raw = df[REQUIRED_COLUMNS]
    blank = raw.apply(lambda s: s.isna() | s.astype(str).str.strip().eq(""))
    numbers = raw.apply(
        lambda s: pd.to_numeric(
            s.astype(str) if s.dtype == bool else s, errors="coerce"
        )
    ).astype(float)

    # Setiap baris hanya masuk ke satu kategori, sesuai urutan berikut.
    missing = blank.any(axis=1)
    non_numeric = (numbers.isna() & ~blank).any(axis=1) & ~missing
    infinite = np.isinf(numbers).any(axis=1) & ~(missing | non_numeric)
    out_of_range = (numbers.abs() > MAX_ABS_VALUE).any(axis=1) & ~(
        missing | non_numeric | infinite
    )
    invalid = missing | non_numeric | infinite | out_of_range

    cleaned = df.loc[~invalid].copy()
    for column in REQUIRED_COLUMNS:
        cleaned[column] = pd.to_numeric(cleaned[column])

    report = CleaningReport(
        total_rows=len(df),
        valid_rows=len(cleaned),
        missing_rows=int(missing.sum()),
        non_numeric_rows=int(non_numeric.sum()),
        infinite_rows=int(infinite.sum()),
        out_of_range_rows=int(out_of_range.sum()),
        possible_duplicates=int(cleaned.duplicated().sum()),
        negative_rows=int((cleaned[REQUIRED_COLUMNS] < 0).any(axis=1).sum()),
        removed_row_numbers=tuple(int(i) + 1 for i in np.flatnonzero(invalid)[:10]),
    )
    return cleaned, report


def get_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    return df[REQUIRED_COLUMNS].corr()
