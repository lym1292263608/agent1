"""统一路径处理：区分「开发运行」与「PyInstaller 打包后运行」。

- 可写数据（配置、数据库）：打包后写到用户数据目录（%APPDATA%\\CETStudyHelper），
  避免写入只读的 exe 解压目录。
- 只读资源（内置词表等）：开发时取项目目录，打包后取 PyInstaller 的 _MEIPASS。
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def project_root() -> Path:
    """app 包的上一级，即项目根目录。"""
    return Path(__file__).resolve().parent.parent


def app_data_dir() -> Path:
    """可写数据目录：开发时用项目根目录，打包后用用户数据目录。"""
    if is_frozen():
        base = os.environ.get("APPDATA") or str(Path.home())
        d = Path(base) / "CETStudyHelper"
    else:
        d = project_root()
    d.mkdir(parents=True, exist_ok=True)
    return d


def resource_path(relative: str) -> Path:
    """只读资源路径（如 data/cet_vocab.csv）。"""
    if is_frozen():
        base = Path(getattr(sys, "_MEIPASS", project_root()))
    else:
        base = project_root()
    return base / relative
