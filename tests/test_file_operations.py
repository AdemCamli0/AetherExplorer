import pytest
from core.file_operations import safe_move, available_destination


def test_safe_move_renames_conflict(tmp_path):
    source = tmp_path / "source.txt"
    source.write_text("source")
    destination_dir = tmp_path / "destination"
    destination_dir.mkdir()
    destination = destination_dir / "source.txt"
    destination.write_text("existing")
    moved = safe_move(str(source), str(destination), conflict="rename")
    assert moved.name == "source (1).txt"
    assert moved.read_text() == "source"


def test_safe_move_missing_source(tmp_path):
    with pytest.raises(FileNotFoundError):
        safe_move(str(tmp_path / "missing.txt"), str(tmp_path / "target.txt"))


def test_available_destination(tmp_path):
    first = tmp_path / "file.txt"
    first.write_text("a")
    candidate = available_destination(first)
    assert candidate.name == "file (1).txt"
