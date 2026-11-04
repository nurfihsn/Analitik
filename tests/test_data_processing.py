import pandas as pd
from src.data_processing import validate_schema, clean_data


def test_validate_schema_valid():
    df = pd.DataFrame({"Jam Tatap Muka": [1], "Jam Online": [2], "Nilai Akhir": [80]})
    is_valid, missing = validate_schema(df)
    assert is_valid is True
    assert len(missing) == 0


def test_validate_schema_invalid():
    df = pd.DataFrame({"Jam Tatap Muka": [1], "Nilai Akhir": [80]})
    is_valid, missing = validate_schema(df)
    assert is_valid is False
    assert "Jam Online" in missing


def test_clean_data_handles_missing_and_duplicates():
    df = pd.DataFrame(
        {
            "Jam Tatap Muka": [10, 10, None, 15],
            "Jam Online": [15, 15, 12, 10],
            "Nilai Akhir": [80, 80, 85, None],
        }
    )

    cleaned_df, stats = clean_data(df)

    assert cleaned_df.shape[0] == 1
    assert stats["duplicates_removed"] == 1
    assert stats["missing_removed"] == 2


def test_clean_data_treats_infinite_values_as_missing():
    df = pd.DataFrame(
        {
            "Jam Tatap Muka": ["10", "inf", "12"],
            "Jam Online": [15, 14, 13],
            "Nilai Akhir": [80, 85, 90],
        }
    )

    cleaned_df, stats = clean_data(df)

    assert cleaned_df.shape[0] == 2
    assert stats["missing_removed"] == 1


def test_clean_data_drops_non_numeric_values():
    df = pd.DataFrame(
        {"Jam Tatap Muka": [10, "abc"], "Jam Online": [15, 14], "Nilai Akhir": [80, 85]}
    )

    cleaned_df, stats = clean_data(df)

    assert cleaned_df.shape[0] == 1
    assert stats["missing_removed"] == 1


def test_clean_data_does_not_modify_input():
    df = pd.DataFrame(
        {
            "Jam Tatap Muka": ["10", "11"],
            "Jam Online": [15, 14],
            "Nilai Akhir": [80, 85],
        }
    )

    clean_data(df)

    assert df["Jam Tatap Muka"].tolist() == ["10", "11"]
