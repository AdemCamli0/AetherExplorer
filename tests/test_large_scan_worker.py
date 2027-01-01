from core.scanner import ScanResult, classify_system_file
from workers import large_scan_worker
from workers.large_scan_worker import LargeScanWorker


def test_large_scan_emits_first_large_file_immediately(monkeypatch):
    worker = LargeScanWorker(["test-root"], minimum_size=10)
    batches = []
    events = []
    worker.files_found.connect(lambda files: (batches.extend(files), events.append("file")))
    worker.finished.connect(lambda *_: events.append("finished"))

    def fake_scan_directory(root, **kwargs):
        callback = kwargs["file_callback"]
        callback({"name": "large.bin", "path": "test-root/large.bin", "size": 100, "modified": 0})
        assert batches, "The first large file should be delivered before scanning finishes."
        callback({"name": "small.bin", "path": "test-root/small.bin", "size": 5, "modified": 0})
        return ScanResult(file_count=2)

    monkeypatch.setattr(large_scan_worker, "scan_directory", fake_scan_directory)
    worker.run()

    assert [item["name"] for item in batches] == ["large.bin"]
    assert events == ["file", "finished"]


def test_system_file_classification_and_worker_label(monkeypatch):
    system_type, reason = classify_system_file(
        r"C:\Windows\System32\drivers\file.sys",
        "file.sys",
    )
    assert system_type == "System"
    assert "Windows" in reason

    worker = LargeScanWorker(["test-root"], minimum_size=10)
    batches = []
    worker.files_found.connect(batches.extend)
    monkeypatch.setattr(
        large_scan_worker,
        "scan_directory",
        lambda root, **kwargs: (
            kwargs["file_callback"]({
                "name": "pagefile.sys",
                "path": r"C:\pagefile.sys",
                "size": 100,
                "modified": 0,
            }),
            ScanResult(file_count=1),
        )[1],
    )
    worker.run()
    assert batches[0]["system_type"] == "System"
    assert "paging" in batches[0]["system_reason"].casefold()
