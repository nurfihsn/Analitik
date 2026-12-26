from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from src.config import (
    FEATURE_COLUMNS,
    MIN_ROWS_EVALUATION,
    MIN_ROWS_PREDICTION,
    TARGET_COLUMN,
)
from src.linear_algebra import compute_design_matrix


@dataclass(frozen=True)
class Evaluation:
    """Hasil leave-one-out: tiap observasi diprediksi oleh model tanpa dirinya."""

    rows: int
    actual: np.ndarray
    predicted: np.ndarray
    mae: float
    mse: float
    rmse: float
    r2: float | None


def fit_model(df: pd.DataFrame) -> LinearRegression:
    if len(df) < MIN_ROWS_PREDICTION:
        raise ValueError(f"Model memerlukan minimal {MIN_ROWS_PREDICTION} baris data.")
    model = LinearRegression()
    model.fit(df[FEATURE_COLUMNS], df[TARGET_COLUMN])
    return model


def evaluate_leave_one_out(df: pd.DataFrame) -> Evaluation:
    """Hitung leave-one-out secara eksak lewat leverage tanpa melatih ulang n kali."""
    if len(df) < MIN_ROWS_EVALUATION:
        raise ValueError(
            f"Evaluasi memerlukan minimal {MIN_ROWS_EVALUATION} baris data."
        )

    design = compute_design_matrix(df[FEATURE_COLUMNS])
    actual = df[TARGET_COLUMN].to_numpy(dtype=float)
    pseudo_inverse = np.linalg.pinv(design)
    leverage = np.einsum("ij,ji->i", design, pseudo_inverse)
    if np.any(leverage > 1 - 1e-8):
        raise ValueError(
            "Ada observasi yang sendirian menentukan salah satu koefisien, "
            "sehingga evaluasi tidak dapat dihitung."
        )

    residual = actual - design @ (pseudo_inverse @ actual)
    errors = residual / (1 - leverage)
    mse = float(np.mean(errors**2))
    total = float(np.sum((actual - actual.mean()) ** 2))
    # R-squared tidak terdefinisi jika seluruh nilai target sama.
    r2 = None if np.ptp(actual) == 0 else 1 - float(np.sum(errors**2)) / total

    return Evaluation(
        rows=len(df),
        actual=actual,
        predicted=actual - errors,
        mae=float(np.mean(np.abs(errors))),
        mse=mse,
        rmse=float(np.sqrt(mse)),
        r2=r2,
    )


def is_unusual_combination(df: pd.DataFrame, point: list[float]) -> bool:
    """Deteksi kombinasi input yang jauh dari data walau tiap nilainya masih dalam rentang."""
    design = compute_design_matrix(df[FEATURE_COLUMNS])
    pseudo_inverse = np.linalg.pinv(design)
    target = np.array([1.0, *point])
    weights = target @ pseudo_inverse
    if not np.allclose(weights @ design, target):
        return True
    max_leverage = np.einsum("ij,ji->i", design, pseudo_inverse).max()
    return bool(weights @ weights > max_leverage + 1e-9)


def variance_inflation(df: pd.DataFrame) -> float | None:
    """VIF untuk dua variabel bebas. None jika salah satunya konstan."""
    features = df[FEATURE_COLUMNS]
    if (features.nunique() < 2).any():
        return None
    shared = float(features.iloc[:, 0].corr(features.iloc[:, 1])) ** 2
    return float("inf") if shared > 1 - 1e-12 else 1 / (1 - shared)


def format_equation(model: LinearRegression) -> str:
    def signed(value: float) -> str:
        rounded = round(float(value), 2)
        return f"{'-' if rounded < 0 else '+'} {abs(rounded):.2f}"

    terms = " ".join(
        f"{signed(coef)} × {name}"
        for coef, name in zip(model.coef_, FEATURE_COLUMNS, strict=True)
    )
    return f"{TARGET_COLUMN} = {float(model.intercept_):.2f} {terms}"


def describe_effect(coefficient: float, feature: str) -> str:
    """Kalimat asosiasi, bukan sebab-akibat."""
    rounded = round(float(coefficient), 2)
    if rounded == 0:
        return f"Perubahan {feature} hampir tidak berkaitan dengan perubahan nilai."
    direction = "lebih tinggi" if rounded > 0 else "lebih rendah"
    return (
        f"Tambahan 1 {feature} berkaitan dengan nilai rata-rata "
        f"{abs(rounded):.2f} poin {direction}, dengan variabel lain tetap."
    )
