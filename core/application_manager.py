"""Installed application discovery through Windows registries."""
from __future__ import annotations

import os
import winreg
from pathlib import Path
from typing import Callable


def _read_registry_key(hive: int, key_path: str,
                       cancel_callback: Callable[[], bool] | None = None) -> list[dict]:
    apps: list[dict] = []
    try:
        with winreg.OpenKey(hive, key_path, 0, winreg.KEY_READ) as key:
            for index in range(winreg.QueryInfoKey(key)[0]):
                if cancel_callback and cancel_callback():
                    break
                try:
                    subkey_name = winreg.EnumKey(key, index)
                    with winreg.OpenKey(key, subkey_name) as subkey:
                        values = {}
                        for value_index in range(winreg.QueryInfoKey(subkey)[1]):
                            try:
                                name, value, _ = winreg.EnumValue(subkey, value_index)
                                values[name] = value
                            except OSError:
                                break
                        name = values.get("DisplayName")
                        if not name:
                            continue
                        apps.append({
                            "name": str(name), "publisher": str(values.get("Publisher") or "Unknown"),
                            "version": str(values.get("DisplayVersion") or "Unknown"),
                            "install_date": str(values.get("InstallDate") or "Unknown"),
                            "install_location": str(values.get("InstallLocation") or "Unknown").strip('"'),
                            "registry_size_kb": values.get("EstimatedSize", None),
                        })
                except OSError:
                    continue
    except OSError:
        pass
    return apps


def directory_size(path: str, cancel_callback: Callable[[], bool] | None = None) -> int:
    total = 0
    if not path:
        return 0
    root = Path(path)
    if not root.exists():
        return 0
    for current, dirs, files in os.walk(root, followlinks=False, topdown=True):
        if cancel_callback and cancel_callback():
            break
        dirs[:] = [d for d in dirs if not os.path.islink(os.path.join(current, d))]
        for filename in files:
            if cancel_callback and cancel_callback():
                return total
            try:
                total += os.path.getsize(os.path.join(current, filename))
            except OSError:
                pass
    return total


def get_installed_applications(
    cancel_callback: Callable[[], bool] | None = None,
    update_callback: Callable[[dict], None] | None = None,
    discovery_callback: Callable[[list[dict]], None] | None = None,
) -> list[dict]:
    if os.name != "nt":
        return []
    paths = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]
    unique: dict[str, dict] = {}
    for hive, path in paths:
        if cancel_callback and cancel_callback():
            break
        for app in _read_registry_key(hive, path, cancel_callback):
            key = app["name"].casefold()
            if key not in unique:
                unique[key] = app

    applications = sorted(unique.values(), key=lambda item: item["name"].casefold())
    for app in applications:
        try:
            registry_size = int(app["registry_size_kb"]) * 1024 if app["registry_size_kb"] else 0
        except (TypeError, ValueError):
            registry_size = 0
        app["size"] = registry_size
        app["size_type"] = "Registry estimate" if registry_size else "Unknown"
    if discovery_callback:
        discovery_callback([dict(app) for app in applications])

    size_cache: dict[str, int] = {}
    for app in applications:
        if cancel_callback and cancel_callback():
            return []
        location = app["install_location"].strip('"')
        if location and Path(location).exists():
            normalized = str(Path(location).resolve()).casefold()
            if normalized not in size_cache:
                size_cache[normalized] = directory_size(location, cancel_callback)
            if cancel_callback and cancel_callback():
                return []
            app["size"] = size_cache[normalized]
            app["size_type"] = "Calculated"
            if update_callback:
                update_callback(dict(app))
    return applications
