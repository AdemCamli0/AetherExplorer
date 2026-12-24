"""Windows drive discovery and basic disk information."""
from __future__ import annotations

import os
import psutil
from dataclasses import dataclass


@dataclass
class DriveInfo:
    device: str
    mountpoint: str
    fstype: str
    total: int
    used: int
    free: int
    percent: float
    label: str = ""


def get_volume_label(path: str) -> str:
    if os.name != "nt":
        return ""
    try:
        import ctypes
        drive = os.path.abspath(path)
        buf = ctypes.create_unicode_buffer(260)
        if ctypes.windll.kernel32.GetVolumeInformationW(drive, buf, len(buf), None, None, None, None, 0):
            return buf.value
    except Exception:
        pass
    return ""


def list_drives() -> list[DriveInfo]:
    result: list[DriveInfo] = []
    for partition in psutil.disk_partitions(all=False):
        if "cdrom" in partition.opts.lower() or not os.path.exists(partition.mountpoint):
            continue
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            result.append(DriveInfo(
                device=partition.device,
                mountpoint=partition.mountpoint,
                fstype=partition.fstype,
                total=usage.total,
                used=usage.used,
                free=usage.free,
                percent=usage.percent,
                label=get_volume_label(partition.mountpoint),
            ))
        except (PermissionError, OSError):
            continue
    return result
