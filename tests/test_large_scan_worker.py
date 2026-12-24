from core.scanner import ScanResult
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
