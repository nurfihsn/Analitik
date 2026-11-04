import numpy as np
import pandas as pd

REQUIRED_COLUMNS = ["Jam Tatap Muka", "Jam Online", "Nilai Akhir"]


def validate_schema(df: pd.DataFrame) -> tuple[bool, list[str]]:
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]

    if missing:
        return False, missing
    return True, []


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    initial_rows = df.shape[0]

    df_clean = df.drop_duplicates().copy()
    after_duplicates = df_clean.shape[0]

    for col in REQUIRED_COLUMNS:
        df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce")

    # Teks seperti "inf" terbaca sebagai nilai tak hingga dan merusak regresi, jadi dianggap data kosong.
    df_clean[REQUIRED_COLUMNS] = df_clean[REQUIRED_COLUMNS].replace(
        [np.inf, -np.inf], np.nan
    )
    df_clean = df_clean.dropna(subset=REQUIRED_COLUMNS)
    final_rows = df_clean.shape[0]

    stats = {
        "duplicates_removed": initial_rows - after_duplicates,
        "missing_removed": after_duplicates - final_rows,
    }

    return df_clean, stats


def get_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    return df[REQUIRED_COLUMNS].corr()
