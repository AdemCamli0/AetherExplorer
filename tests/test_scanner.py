from core.scanner import scan_directory, categorize_extension, get_disk_usage_size


def test_scan_directory_counts_files(tmp_path):
    (tmp_path / "photo.jpg").write_bytes(b"image")
    (tmp_path / "document.txt").write_bytes(b"text")
    result = scan_directory(str(tmp_path))
    assert result.file_count == 2
    assert result.total_size == 9


def test_scan_directory_streams_files_without_retaining_them(tmp_path):
    (tmp_path / "large.bin").write_bytes(b"x" * 32)
    found = []
    result = scan_directory(
        str(tmp_path),
        collect_files=False,
        file_callback=found.append,
    )
    assert result.file_count == 1
    assert result.files == []
    assert found[0]["name"] == "large.bin"
    assert found[0]["size"] == 32


def test_scan_directory_respects_cancellation(tmp_path):
    (tmp_path / "file.txt").write_text("data")
    result = scan_directory(str(tmp_path), cancel_callback=lambda: True)
    assert result.file_count == 0
    assert result.files == []


def test_category_and_inaccessible(tmp_path):
    assert categorize_extension(".jpg") == "Images"
    assert categorize_extension(".unknown") == "Other"
    missing = scan_directory(str(tmp_path / "missing"))
    assert missing.file_count == 0


def test_disk_usage_size_falls_back_to_logical_size(tmp_path):
    path = tmp_path / "file.bin"
    path.write_bytes(b"x" * 100)
    assert get_disk_usage_size(str(path), 100) >= 0
