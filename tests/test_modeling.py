import numpy as np
import pandas as pd
import pytest

from src.modeling import (
    MIN_ROWS_EVALUATION,
    fit_full_model,
    format_equation,
    train_and_evaluate,
)


def _sample_frame(rows: int) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    tm = rng.uniform(5, 20, rows)
    ol = rng.uniform(5, 20, rows)
    return pd.DataFrame(
        {
            "Jam Tatap Muka": tm,
            "Jam Online": ol,
            "Nilai Akhir": 40 + 3 * tm + 1 * ol + rng.normal(0, 0.5, rows),
        }
    )


def test_train_and_evaluate_returns_finite_metrics():
    _, metrics, X_test, y_test, y_pred = train_and_evaluate(
        _sample_frame(MIN_ROWS_EVALUATION)
    )

    assert len(X_test) >= 2
    assert len(y_test) == len(y_pred)
    assert all(np.isfinite(value) for value in metrics.values())


def test_train_and_evaluate_rejects_too_few_rows():
    with pytest.raises(ValueError):
        train_and_evaluate(_sample_frame(MIN_ROWS_EVALUATION - 1))


def test_fit_full_model_recovers_coefficients():
    model = fit_full_model(_sample_frame(200))

    np.testing.assert_allclose(model.coef_, [3, 1], atol=0.1)


def test_format_equation_uses_sign_instead_of_brackets():
    class FakeModel:
        intercept_ = 57.074
        coef_ = np.array([2.412, -0.217])

    equation = format_equation(FakeModel())

    assert equation == "Nilai Akhir = 57.07 + 2.41 × Jam Tatap Muka - 0.22 × Jam Online"
    assert "(" not in equation


def test_format_equation_does_not_print_negative_zero():
    class FakeModel:
        intercept_ = 1.0
        coef_ = np.array([-0.001, 0.0])

    assert "- 0.00" not in format_equation(FakeModel())
