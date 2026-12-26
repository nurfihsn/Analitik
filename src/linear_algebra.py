import numpy as np
import pandas as pd


def compute_design_matrix(X_df: pd.DataFrame) -> np.ndarray:
    X_mat = X_df.to_numpy(dtype=float)
    ones = np.ones((X_mat.shape[0], 1))
    return np.hstack((ones, X_mat))


def compute_coefficients_pinv(X_design: np.ndarray, y_series: pd.Series) -> np.ndarray:
    y_vec = y_series.to_numpy(dtype=float)
    if X_design.shape[0] != y_vec.shape[0]:
        raise ValueError("Jumlah baris matriks desain dan vektor target berbeda.")
    if not (np.isfinite(X_design).all() and np.isfinite(y_vec).all()):
        raise ValueError("Data mengandung nilai kosong atau tak hingga.")
    return np.linalg.pinv(X_design) @ y_vec


def matrix_diagnostics(X_design: np.ndarray) -> tuple[int, float]:
    """Kembalikan rank dan condition number matriks desain."""
    rank = int(np.linalg.matrix_rank(X_design))
    return rank, float(np.linalg.cond(X_design))


def format_matrix_latex(mat: np.ndarray, max_rows: int = 5, name: str = "X") -> str:
    if len(mat) == 0 or max_rows < 1:
        raise ValueError("Matriks kosong tidak dapat ditampilkan.")

    def number(value: float) -> str:
        text = f"{value:.2f}"
        return "0.00" if text == "-0.00" else text

    lines = [
        " & ".join(number(value) for value in np.atleast_1d(row)) + r" \\"
        for row in mat[:max_rows]
    ]
    if len(mat) > max_rows:
        columns = np.atleast_1d(mat[0]).size
        lines.append(" & ".join([r"\vdots"] * columns) + r" \\")
    body = "\n".join(lines)
    return f"{name} = \\begin{{bmatrix}}\n{body}\n\\end{{bmatrix}}"
