import json

import pytest

from app.core import data_initialization


def test_initialization_copies_missing_files_and_preserves_saved_records(tmp_path):
    seed, data = tmp_path / "seed", tmp_path / "data"
    seed.mkdir()
    (seed / "users.json").write_text('[{"email": "seed@example.com"}]')
    data_initialization.initialize_data(seed, data)
    assert json.loads((data / "users.json").read_text()) == [{"email": "seed@example.com"}]
    assert json.loads((data / "orders.json").read_text()) == []
    (data / "users.json").write_text('[{"email": "saved@example.com"}]')
    (data / "orders.json").write_text('[{"order_id": "saved-order"}]')
    (data / "drivers.json").unlink()
    (seed / "drivers.json").write_text('[{"id": "seed-driver"}]')
    before = {name: (data / name).read_bytes() for name in ["users.json", "orders.json"]}
    data_initialization.initialize_data(seed, data)
    assert json.loads((data / "drivers.json").read_text()) == [{"id": "seed-driver"}]
    assert {name: (data / name).read_bytes() for name in before} == before
    assert sorted(path.name for path in data.iterdir()) == sorted(data_initialization.DATA_FILES)


@pytest.mark.parametrize("contents", ["{", "{}"])
def test_invalid_seed_does_not_create_a_partial_data_file(tmp_path, contents):
    seed, data = tmp_path / "seed", tmp_path / "data"
    seed.mkdir()
    (seed / "users.json").write_text(contents)
    with pytest.raises(ValueError):
        data_initialization.initialize_data(seed, data)
    assert list(data.iterdir()) == []


def test_failed_initialization_preserves_existing_data_and_cleans_temporary_file(tmp_path, monkeypatch):
    seed, data = tmp_path / "seed", tmp_path / "data"
    seed.mkdir()
    data.mkdir()
    saved = data / "orders.json"
    saved.write_text('[{"order_id": "saved-order"}]')
    before = saved.read_bytes()

    def fail(records, file, **options):
        file.write("[")
        raise OSError("Disk full")

    monkeypatch.setattr(data_initialization.json, "dump", fail)
    with pytest.raises(OSError, match="Disk full"):
        data_initialization.initialize_data(seed, data)
    assert saved.read_bytes() == before
    assert list(data.iterdir()) == [saved]
