import numpy as np
import pandas as pd
import pytest

from src.linear_algebra import (
    compute_coefficients_pinv,
    compute_design_matrix,
    format_matrix_latex,
    matrix_diagnostics,
)


def test_compute_design_matrix():
    df = pd.DataFrame({"X1": [2, 4], "X2": [3, 5]})

    X_design = compute_design_matrix(df)

    assert X_design.shape == (2, 3)
    np.testing.assert_array_equal(X_design[:, 0], np.array([1, 1]))
    np.testing.assert_array_equal(X_design[:, 1:], df.to_numpy())


def test_compute_coefficients():
    df_X = pd.DataFrame({"X1": [1, 2, 3]})
    y = pd.Series([5, 8, 11])

    X_design = compute_design_matrix(df_X)
    beta = compute_coefficients_pinv(X_design, y)

    np.testing.assert_almost_equal(beta[0], 2.0, decimal=5)
    np.testing.assert_almost_equal(beta[1], 3.0, decimal=5)


def test_rank_deficient_design_gives_finite_minimum_norm_solution():
    X_design = compute_design_matrix(pd.DataFrame({"X1": [1, 2, 3], "X2": [2, 4, 6]}))

    beta = compute_coefficients_pinv(X_design, pd.Series([2, 4, 6]))

    assert matrix_diagnostics(X_design)[0] == 2
    assert np.isfinite(beta).all()
    np.testing.assert_allclose(X_design @ beta, [2, 4, 6])


@pytest.mark.parametrize("target", [[1, 2], [1, np.nan, 3]])
def test_coefficients_reject_bad_input(target):
    X_design = compute_design_matrix(pd.DataFrame({"X1": [1, 2, 3]}))

    with pytest.raises(ValueError):
        compute_coefficients_pinv(X_design, pd.Series(target))


def test_format_matrix_latex_truncates_and_hides_negative_zero():
    latex = format_matrix_latex(np.array([[-0.0001, 1.0]] * 7), max_rows=2)

    assert "-0.00" not in latex
    assert r"\vdots & \vdots" in latex


def test_format_matrix_latex_rejects_empty_matrix():
    with pytest.raises(ValueError):
        format_matrix_latex(np.empty((0, 3)))
