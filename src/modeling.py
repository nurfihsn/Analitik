import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

FEATURE_COLUMNS = ["Jam Tatap Muka", "Jam Online"]
TARGET_COLUMN = "Nilai Akhir"

# Dengan test_size 0.2, R-squared baru terdefinisi jika data uji minimal 2 baris (total minimal 6 baris).
MIN_ROWS_EVALUATION = 6
MIN_ROWS_PREDICTION = 5


def train_and_evaluate(
    df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42
):
    if df.shape[0] < MIN_ROWS_EVALUATION:
        raise ValueError(
            f"Evaluasi model memerlukan minimal {MIN_ROWS_EVALUATION} baris data, tersedia {df.shape[0]}."
        )

    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )

    model = LinearRegression()
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    metrics = {
        "r2": r2_score(y_test, y_pred),
        "mse": mean_squared_error(y_test, y_pred),
        "rmse": np.sqrt(mean_squared_error(y_test, y_pred)),
        "mae": mean_absolute_error(y_test, y_pred),
    }

    return model, metrics, X_test, y_test, y_pred


def fit_full_model(df: pd.DataFrame) -> LinearRegression:
    model = LinearRegression()
    model.fit(df[FEATURE_COLUMNS], df[TARGET_COLUMN])
    return model
