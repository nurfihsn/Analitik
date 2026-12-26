import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import LeaveOneOut, cross_val_predict

from src.config import FEATURE_COLUMNS, MIN_ROWS_EVALUATION, TARGET_COLUMN
from src.modeling import (
    describe_effect,
    evaluate_leave_one_out,
    fit_model,
    format_equation,
    is_unusual_combination,
    variance_inflation,
)


def make_frame(tm, ol, target) -> pd.DataFrame:
    return pd.DataFrame({"Jam Tatap Muka": tm, "Jam Online": ol, "Nilai Akhir": target})


def random_frame(rows: int, noise: float = 0.5) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    tm = rng.uniform(5, 20, rows)
    ol = rng.uniform(5, 20, rows)
    return make_frame(tm, ol, 40 + 3 * tm + ol + rng.normal(0, noise, rows))


@pytest.mark.parametrize("rows, noise", [(MIN_ROWS_EVALUATION, 0.5), (40, 10)])
def test_leave_one_out_matches_scikit_learn(rows, noise):
    df = random_frame(rows, noise)
    expected = cross_val_predict(
        LinearRegression(), df[FEATURE_COLUMNS], df[TARGET_COLUMN], cv=LeaveOneOut()
    )

    result = evaluate_leave_one_out(df)

    np.testing.assert_allclose(result.predicted, expected)
    np.testing.assert_allclose(result.mse, np.mean((df[TARGET_COLUMN] - expected) ** 2))


def test_noiseless_relationship_is_recovered():
    df = random_frame(30, noise=0)

    np.testing.assert_allclose(fit_model(df).coef_, [3, 1])
    assert evaluate_leave_one_out(df).r2 == pytest.approx(1)


def test_constant_target_has_no_r_squared():
    df = make_frame(range(10), [3, 1, 4, 1, 5, 9, 2, 6, 5, 3], [80] * 10)

    assert evaluate_leave_one_out(df).r2 is None


def test_uninformative_features_can_give_negative_r_squared():
    rng = np.random.default_rng(1)
    df = make_frame(rng.random(12), rng.random(12), rng.random(12))

    assert evaluate_leave_one_out(df).r2 < 0


def test_evaluation_rejects_too_few_rows():
    with pytest.raises(ValueError):
        evaluate_leave_one_out(random_frame(MIN_ROWS_EVALUATION - 1))


def test_evaluation_rejects_point_that_alone_defines_a_coefficient():
    df = make_frame(range(8), [0] * 7 + [1], range(8))

    with pytest.raises(ValueError, match="sendirian"):
        evaluate_leave_one_out(df)


def test_variance_inflation():
    collinear = make_frame(range(6), range(0, 12, 2), range(6))
    constant = make_frame([5] * 6, range(6), range(6))

    assert variance_inflation(collinear) == float("inf")
    assert variance_inflation(constant) is None
    assert variance_inflation(random_frame(500)) < 1.1


def test_unusual_combination_is_detected_inside_marginal_ranges():
    df = make_frame(range(1, 11), [10, 9, 8, 7, 6, 5, 4, 3, 2, 2], range(10))

    assert is_unusual_combination(df, [1, 2])
    assert not is_unusual_combination(df, [5, 6])


def test_format_equation_uses_sign_instead_of_brackets():
    class FakeModel:
        intercept_ = 57.074
        coef_ = np.array([2.412, -0.217])

    equation = format_equation(FakeModel())

    assert equation == "Nilai Akhir = 57.07 + 2.41 × Jam Tatap Muka - 0.22 × Jam Online"


def test_format_equation_does_not_print_negative_zero():
    class FakeModel:
        intercept_ = 1.0
        coef_ = np.array([-0.001, 0.0])

    assert "- 0.00" not in format_equation(FakeModel())


@pytest.mark.parametrize(
    "value, phrase",
    [(2.0, "lebih tinggi"), (-2.0, "lebih rendah"), (-0.001, "hampir tidak")],
)
def test_describe_effect(value, phrase):
    assert phrase in describe_effect(value, "jam online")


def test_describe_effect_does_not_repeat_words():
    assert describe_effect(2.0, "jam online").startswith("Tambahan 1 jam online ")
