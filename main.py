"""英语四六级学习助手 —— 程序入口。

在 PyCharm 中右键运行本文件，或命令行执行： python main.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# 保证以脚本方式运行时可以导入 app 包
sys.path.insert(0, str(Path(__file__).resolve().parent))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from app.config_manager import ConfigManager  # noqa: E402
from app.database import Database  # noqa: E402
from app.vocabulary import Vocabulary  # noqa: E402
from app.ui.main_window import MainWindow  # noqa: E402
from app.ui.theme import STYLE_SHEET  # noqa: E402


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("英语四六级学习助手")
    app.setStyleSheet(STYLE_SHEET)

    config_manager = ConfigManager()
    config_manager.load()
    vocab = Vocabulary()
    db = Database()

    window = MainWindow(config_manager, vocab, db)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
