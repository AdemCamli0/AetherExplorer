"""Preview and execution helpers for file organization."""
from __future__ import annotations

from datetime import datetime
import os
from pathlib import Path
from typing import Iterable

from core.scanner import categorize_extension, is_symlink_or_junction

CATEGORY_DESTINATIONS = {
    "Images": "Images", "Videos": "Videos", "Audio": "Audio", "Documents": "Documents",
    "Archives": "Archives", "Executables": "Executables", "Development Files": "Development",
    "Other": "Other",
}


def _size_bytes(value: str, unit: str) -> int:
    factors = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3}
    return int(float(value) * factors.get(unit.upper(), 1))


def _matches_rule(item: Path, rule: dict) -> bool:
    match = rule.get("match", "").casefold()
    operator = rule.get("operator", "").casefold()
    value = str(rule.get("value", "")).strip()
    stat = item.stat()
    extension = item.suffix.casefold()
    name = item.name.casefold()

    if match == "extension":
        if operator == "no_extension":
            return not item.suffix
        target = value.casefold()
        if target and not target.startswith("."):
            target = "." + target
        if operator == "equals":
            return extension == target
        if operator == "contains":
            return target in extension
        if operator == "starts_with":
            return extension.startswith(target)
        if operator == "ends_with":
            return extension.endswith(target)
        return False
    if match == "name":
        target = value.casefold()
        if operator == "equals":
            return name == target
        if operator == "contains":
            return target in name
        if operator == "starts_with":
            return name.startswith(target)
        if operator == "ends_with":
            return name.endswith(target)
        return False
    if match == "size":
        try:
            target = _size_bytes(value, str(rule.get("unit", "MB")))
        except (TypeError, ValueError):
            return False
        if operator == "greater_than":
            return stat.st_size > target
        if operator == "greater_or_equal":
            return stat.st_size >= target
        if operator == "less_than":
            return stat.st_size < target
        if operator == "less_or_equal":
            return stat.st_size <= target
        if operator == "equals":
            return stat.st_size == target
        return False
    if match == "modified":
        try:
            target = datetime.fromisoformat(value).timestamp()
        except ValueError:
            return False
        modified = stat.st_mtime
        if operator == "after":
            return modified > target
        if operator == "on_or_after":
            return modified >= target
        if operator == "before":
            return modified < target
        if operator == "on_or_before":
            return modified <= target
        if operator == "on_date":
            return datetime.fromtimestamp(modified).date() == datetime.fromisoformat(value).date()
        return False
    return False


def _safe_destination_folder(value: str) -> str:
    folder = Path(value.strip())
    if not value.strip() or folder.is_absolute() or ".." in folder.parts:
        return ""
    return str(folder)


def build_preview(
    source: str,
    destination: str,
    rules: Iterable[dict] | None = None,
    organization_mode: str = "smart",
) -> list[dict]:
    source_path = Path(source)
    destination_path = Path(destination)
    if not source_path.exists() or not source_path.is_dir():
        return []
    preview: list[dict] = []
    custom_rules = [rule for rule in (rules or []) if rule.get("enabled", True)]
    candidates = []
    for directory, directory_names, file_names in os.walk(source_path, followlinks=False):
        directory_names[:] = [
            name for name in directory_names
            if not name.startswith(".aether-organizer-")
            and not (Path(directory) / name).is_symlink()
            and not is_symlink_or_junction(str(Path(directory) / name))
        ]
        for file_name in file_names:
            item = Path(directory) / file_name
            if item.is_symlink() or not item.is_file():
                continue
            candidates.append(item)
    smart_plan = _smart_plan(candidates) if organization_mode == "smart" else {}
    planned_targets: set[Path] = set()
    for item in candidates:
        category = ""
        matched_rule_name = ""
        for rule in custom_rules:
            if _matches_rule(item, rule):
                safe_category = _safe_destination_folder(str(rule.get("destination", "")))
                if safe_category:
                    category = safe_category
                    matched_rule_name = str(rule.get("name", "Custom rule"))
                    break
        if not category:
            predefined = categorize_extension(item.suffix.lower())
            category = (
                smart_plan.get(item.resolve(strict=False), "Other")
                if organization_mode == "smart"
                else _destination_for_mode(item, predefined, organization_mode)
            )
        if organization_mode == "all_root":
            category = "Root"
            target = destination_path / item.name
        else:
            target_folder = destination_path / category
            target = target_folder / item.name
        conflict = "None"
        normalized_target = target.resolve(strict=False)
        if target.exists() or normalized_target in planned_targets:
            conflict = "Exists - will be renamed safely"
        planned_targets.add(normalized_target)
        preview.append({"source": str(item), "destination": str(target), "name": item.name,
                        "size": item.stat().st_size, "conflict": conflict,
                        "category": category, "modified": datetime.fromtimestamp(item.stat().st_mtime).isoformat(),
                        "rule": matched_rule_name})
    return preview


def _destination_for_mode(item: Path, predefined: str, mode: str) -> str:
    if mode == "type":
        if not item.suffix:
            return "No Extension"
        return CATEGORY_DESTINATIONS.get(predefined, "Other")
    if mode == "size":
        size = item.stat().st_size
        if size < 10 * 1024**2:
            return "Small - under 10 MB"
        if size < 100 * 1024**2:
            return "Medium - 10 to 100 MB"
        if size < 1024**3:
            return "Large - 100 MB to 1 GB"
        return "Very Large - 1 GB and above"
    if mode == "name":
        first = item.name[0].upper() if item.name else "#"
        if first.isdigit():
            return "0-9"
        if "A" <= first <= "C":
            return "A-C"
        if "D" <= first <= "F":
            return "D-F"
        if "G" <= first <= "I":
            return "G-I"
        if "J" <= first <= "L":
            return "J-L"
        if "M" <= first <= "O":
            return "M-O"
        if "P" <= first <= "R":
            return "P-R"
        if "S" <= first <= "U":
            return "S-U"
        if "V" <= first <= "Z":
            return "V-Z"
        return "Other"
    if mode == "date":
        created = datetime.fromtimestamp(item.stat().st_ctime)
        return str(
            Path(str(created.year))
            / str(created.month).zfill(2)
            / str(created.day).zfill(2)
        )
    if mode == "all_root":
        return "Root"
    return CATEGORY_DESTINATIONS.get(predefined, "Other")


def _size_range(item: Path) -> str:
    size = item.stat().st_size
    if size < 10 * 1024**2:
        return "Small - under 10 MB"
    if size < 100 * 1024**2:
        return "Medium - 10 to 100 MB"
    if size < 1024**3:
        return "Large - 100 MB to 1 GB"
    return "Very Large - 1 GB and above"


def _name_range(item: Path) -> str:
    first = item.name[0].upper() if item.name else "#"
    if first.isdigit():
        return "0-9"
    if "A" <= first <= "C":
        return "A-C"
    if "D" <= first <= "F":
        return "D-F"
    if "G" <= first <= "I":
        return "G-I"
    if "J" <= first <= "L":
        return "J-L"
    if "M" <= first <= "O":
        return "M-O"
    if "P" <= first <= "R":
        return "P-R"
    if "S" <= first <= "U":
        return "S-U"
    if "V" <= first <= "Z":
        return "V-Z"
    return "Other"


def _date_folder(item: Path) -> str:
    created = datetime.fromtimestamp(item.stat().st_ctime)
    return str(
        Path(str(created.year))
        / str(created.month).zfill(2)
        / str(created.day).zfill(2)
    )


def _smart_plan(candidates: list[Path]) -> dict[Path, str]:
    if not candidates:
        return {}
    type_groups = {
        item.resolve(strict=False): (
            "No Extension"
            if not item.suffix
            else CATEGORY_DESTINATIONS.get(categorize_extension(item.suffix.lower()), "Other")
        )
        for item in candidates
    }
    if len(set(type_groups.values())) > 1:
        return type_groups

    size_groups = {item.resolve(strict=False): _size_range(item) for item in candidates}
    if len(set(size_groups.values())) > 1:
        return size_groups

    name_groups = {item.resolve(strict=False): _name_range(item) for item in candidates}
    if len(set(name_groups.values())) > 1:
        return name_groups

    return {item.resolve(strict=False): _date_folder(item) for item in candidates}
