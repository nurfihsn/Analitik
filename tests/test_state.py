from src import state as dataset_state

VALID = b"Jam Tatap Muka,Jam Online,Nilai Akhir\n1,2,3\n4,5,6\n"
INVALID = b"a,b\n1,2\n"


def new_session() -> dict:
    session: dict = {}
    assert dataset_state.ensure_dataset(session) is None
    return session


def test_first_visit_loads_sample():
    dataset = new_session()["dataset"]

    assert dataset.source == "sample"
    assert len(dataset.frame) == 27


def test_valid_upload_replaces_dataset():
    session = new_session()

    assert dataset_state.apply_upload(session, "a.csv", VALID) is None
    assert session["dataset"].source == "upload"
    assert len(session["dataset"].frame) == 2


def test_invalid_upload_keeps_last_valid_dataset_across_reruns():
    session = new_session()
    dataset_state.apply_upload(session, "a.csv", VALID)
    previous = session["dataset"]

    first = dataset_state.apply_upload(session, "b.csv", INVALID)
    second = dataset_state.apply_upload(session, "b.csv", INVALID)
    dataset_state.clear_upload(session)
    dataset_state.ensure_dataset(session)

    assert first == second
    assert "hilang" in first
    assert session["dataset"] is previous


def test_invalid_upload_in_first_session_keeps_sample():
    session = new_session()

    assert dataset_state.apply_upload(session, "b.csv", INVALID)
    assert session["dataset"].source == "sample"


def test_upload_without_valid_rows_is_rejected():
    session = new_session()
    empty = b"Jam Tatap Muka,Jam Online,Nilai Akhir\nx,y,z\n"

    assert "baris yang valid" in dataset_state.apply_upload(session, "c.csv", empty)
    assert session["dataset"].source == "sample"


def test_explicit_return_to_sample_resets_uploader():
    session = new_session()
    dataset_state.apply_upload(session, "a.csv", VALID)

    dataset_state.use_sample(session)

    assert session["dataset"].source == "sample"
    assert session["uploader_key"] == 1


def test_unusable_sample_is_reported(tmp_path):
    broken = tmp_path / "sample.csv"
    broken.write_bytes(b"")
    session: dict = {}

    assert dataset_state.ensure_dataset(session, broken)
    assert session["dataset"] is None
