import pandas as pd
import pytest

from src.config import MAX_ROWS, MAX_UPLOAD_BYTES
from src.data_processing import DataError, clean_data, load_csv, validate_schema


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


def test_clean_data_keeps_identical_observations():
    df = pd.DataFrame(
        {
            "Jam Tatap Muka": [10, "10", None, 15],
            "Jam Online": [15, 15, 12, 10],
            "Nilai Akhir": [80, 80, 85, None],
        }
    )

    cleaned_df, report = clean_data(df)

    assert cleaned_df.shape[0] == 2
    assert report.possible_duplicates == 1
    assert report.missing_rows == 2
    assert report.removed_row_numbers == (3, 4)


def test_clean_data_treats_infinite_values_as_missing():
    df = pd.DataFrame(
        {
            "Jam Tatap Muka": ["10", "inf", "12"],
            "Jam Online": [15, 14, 13],
            "Nilai Akhir": [80, 85, 90],
        }
    )

    cleaned_df, report = clean_data(df)

    assert cleaned_df.shape[0] == 2
    assert report.infinite_rows == 1


def test_clean_data_drops_non_numeric_values():
    df = pd.DataFrame(
        {"Jam Tatap Muka": [10, "abc"], "Jam Online": [15, 14], "Nilai Akhir": [80, 85]}
    )

    cleaned_df, report = clean_data(df)

    assert cleaned_df.shape[0] == 1
    assert report.non_numeric_rows == 1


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


HEADER = "Jam Tatap Muka,Jam Online,Nilai Akhir"


def csv_bytes(*rows: str, header: str = HEADER) -> bytes:
    return "\n".join([header, *rows]).encode("utf-8")


def test_each_removed_row_is_counted_once():
    frame = load_csv(csv_bytes("abc,,inf", "x,2,3", "inf,2,3", "1e12,2,3", "1,2,3"))

    cleaned, report = clean_data(frame)

    counts = (
        report.missing_rows,
        report.non_numeric_rows,
        report.infinite_rows,
        report.out_of_range_rows,
    )
    assert counts == (1, 1, 1, 1)
    assert sum(counts) == report.total_rows - len(cleaned) == report.removed_rows


def test_negative_values_are_kept_and_reported():
    cleaned, report = clean_data(load_csv(csv_bytes("-1,2,3")))

    assert len(cleaned) == 1
    assert report.negative_rows == 1


@pytest.mark.parametrize(
    "data, message",
    [
        (b"", "kosong"),
        (b"\n\n", "kosong"),
        (csv_bytes("1,2,3,9"), "lebih banyak nilai"),
        (csv_bytes("1,5,2,80"), "lebih banyak nilai"),
        (csv_bytes("1,2,3,4", header=HEADER + ",Jam Online"), "lebih dari sekali"),
        (csv_bytes("1,3", header="Jam Tatap Muka,Nilai Akhir"), "hilang"),
        (csv_bytes("1;2;3", header=HEADER.replace(",", ";")), "hilang"),
        (csv_bytes('"1,2,3'), "rusak"),
        (csv_bytes("1,2,3,x", header=HEADER + ","), "tidak punya nama"),
        (HEADER.encode("utf-16"), "UTF-8"),
        (b"\x00\x01", "bukan teks"),
        (b"x" * (MAX_UPLOAD_BYTES + 1), "10 MB"),
        (csv_bytes(*["1,2,3"] * (MAX_ROWS + 1)), "Jumlah baris"),
        (csv_bytes("1", header=",".join(f"c{i}" for i in range(51))), "Jumlah kolom"),
    ],
)
def test_load_csv_rejects_bad_input(data, message):
    with pytest.raises(DataError, match=message):
        load_csv(data)


@pytest.mark.parametrize(
    "data",
    [
        "\ufeff".encode() + csv_bytes("1,2,3"),
        csv_bytes("1,2,3,", header=HEADER + ","),
        csv_bytes("1,2,3,,"),
        csv_bytes("1,2,3", header=" Jam Tatap Muka , Jam Online ,Nilai Akhir"),
        csv_bytes("1.5,2,3").replace(b"\n", b"\r\n"),
    ],
)
def test_load_csv_accepts_common_spreadsheet_output(data):
    frame = load_csv(data)

    assert list(frame.columns) == HEADER.split(",")
    assert frame.iloc[0]["Jam Online"] == 2
    assert frame.iloc[0]["Nilai Akhir"] == 3


def test_extra_columns_are_preserved():
    frame = load_csv(csv_bytes("1,2,3,A", header=HEADER + ",Kelas"))

    assert frame["Kelas"].tolist() == ["A"]
