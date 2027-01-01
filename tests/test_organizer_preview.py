import os
from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import QApplication, QMessageBox

from app.database import Database
from core.file_organizer import build_preview
from ui.organizer_page import OrganizerPage


def test_organizer_preview_uses_category_folder_cards(tmp_path):
    app = QApplication.instance() or QApplication([])
    source = tmp_path / "source"
    source.mkdir()
    (source / "photo.jpg").write_bytes(b"image")
    (source / "notes.txt").write_text("notes")

    page = OrganizerPage(Database(tmp_path / "db.sqlite"))
    page.source.setText(str(source))
    page.preview()

    assert page.preview_flow.count() == 2
    assert len(page._category_cards) == 2
    assert page.preview_flow.itemAt(0).widget() is page._category_cards[0]
    assert page.preview_flow.itemAt(1).widget() is page._category_cards[1]
    page.close()


def test_custom_rules_support_size_name_date_and_no_extension(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()
    (source / "README").write_text("no extension")
    large = source / "large.bin"
    large.touch()
    large.write_bytes(b"x" * (11 * 1024 * 1024))
    (source / "invoice_2024.pdf").write_text("invoice")
    old = source / "old.txt"
    old.write_text("old")
    os.utime(old, (datetime(2020, 1, 1).timestamp(),) * 2)

    rules = [
        {"name": "No extension", "match": "extension", "operator": "no_extension",
         "value": "", "destination": "No Extension", "enabled": True},
        {"name": "Large", "match": "size", "operator": "greater_than",
         "value": "10", "unit": "MB", "destination": "Large", "enabled": True},
        {"name": "Invoices", "match": "name", "operator": "contains",
         "value": "invoice", "destination": "Invoices", "enabled": True},
        {"name": "Old", "match": "modified", "operator": "before",
         "value": "2021-01-01", "destination": "Old", "enabled": True},
    ]
    preview = build_preview(str(source), str(destination), rules)
    categories = {item["name"]: item["category"] for item in preview}

    assert categories["README"] == "No Extension"
    assert categories["large.bin"] == "Large"
    assert categories["invoice_2024.pdf"] == "Invoices"
    assert categories["old.txt"] == "Old"


def test_unsafe_custom_destination_falls_back_to_predefined(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()
    (source / "README").write_text("no extension")
    rules = [{
        "name": "Unsafe", "match": "extension", "operator": "no_extension",
        "value": "", "destination": "../Escape", "enabled": True,
    }]
    preview = build_preview(
        str(source),
        str(destination),
        rules,
        organization_mode="type",
    )
    assert preview[0]["category"] == "No Extension"


def test_same_folder_apply_stages_and_organizes_without_temp_leftover(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    (source / "photo.jpg").write_bytes(b"image")
    database = Database(tmp_path / "db.sqlite")
    page = OrganizerPage(database)
    page.source.setText(str(source))
    page.sort_mode.setCurrentText("Smart auto")
    page.preview()
    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *args, **kwargs: QMessageBox.StandardButton.Yes,
    )
    monkeypatch.setattr(QMessageBox, "information", lambda *args, **kwargs: None)

    page.apply()

    assert not (source / "photo.jpg").exists()
    assert list(source.rglob("photo.jpg"))
    assert not list(source.glob(".aether-organizer-*"))
    assert any(row["status"] == "Success" for row in database.history_rows())
    page.close()


def test_recursive_preview_and_all_root_mode(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    nested = source / "nested"
    nested.mkdir()
    (source / "root.jpg").write_bytes(b"root")
    (nested / "child.txt").write_text("child")
    (nested / "child.jpg").write_bytes(b"child")

    preview = build_preview(
        str(source),
        str(source),
        organization_mode="all_root",
    )
    assert len(preview) == 3
    assert all(Path(item["destination"]).parent == source for item in preview)
    assert {item["category"] for item in preview} == {"Root"}


def test_organization_modes_create_expected_folders(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()
    (source / "README").write_text("no extension")
    (source / "photo.jpg").write_bytes(b"x" * (20 * 1024**2))
    (source / "alpha.txt").write_text("alpha")

    type_preview = build_preview(str(source), str(destination), organization_mode="type")
    type_categories = {item["name"]: item["category"] for item in type_preview}
    assert type_categories["README"] == "No Extension"
    assert type_categories["photo.jpg"] == "Images"

    size_preview = build_preview(str(source), str(destination), organization_mode="size")
    size_categories = {item["name"]: item["category"] for item in size_preview}
    assert size_categories["photo.jpg"] == "Medium - 10 to 100 MB"

    name_preview = build_preview(str(source), str(destination), organization_mode="name")
    name_categories = {item["name"]: item["category"] for item in name_preview}
    assert name_categories["alpha.txt"] == "A-C"

    smart_preview = build_preview(str(source), str(destination), organization_mode="smart")
    smart_photo = next(item for item in smart_preview if item["name"] == "photo.jpg")
    assert smart_photo["category"] == "Images"


def test_smart_auto_falls_back_to_size_then_name_then_date(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "small.jpg").write_bytes(b"x" * (1 * 1024**2))
    (source / "large.jpg").write_bytes(b"x" * (20 * 1024**2))
    preview = build_preview(str(source), str(source), organization_mode="smart")
    categories = {item["name"]: item["category"] for item in preview}
    assert categories["small.jpg"] == "Small - under 10 MB"
    assert categories["large.jpg"] == "Medium - 10 to 100 MB"
