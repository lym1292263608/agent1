"""主窗口：查词 + 生词本/错题本 标签页，后台线程调用模型。"""

from __future__ import annotations

import json
from typing import Optional

from PyQt6.QtCore import Qt, QThread, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton,
    QScrollArea, QTabWidget, QVBoxLayout, QWidget,
)

from ..config_manager import ConfigManager, ModelConfig
from ..database import Database
from ..llm_client import LLMClient, LLMError
from ..vocabulary import Vocabulary
from .card_widget import CardWidget
from .notebook_widget import NotebookWidget
from .settings_dialog import SettingsDialog


class LLMWorker(QThread):
    """后台查询线程，避免阻塞界面。"""

    finished = pyqtSignal(dict)
    failed = pyqtSignal(str)

    def __init__(self, config: ModelConfig, word: str) -> None:
        super().__init__()
        self.config = config
        self.word = word

    def run(self) -> None:
        try:
            data = LLMClient(self.config).analyze_word(self.word)
            self.finished.emit(data)
        except LLMError as exc:
            self.failed.emit(str(exc))
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(f"发生未知错误：{exc}")


class MainWindow(QMainWindow):
    def __init__(self, config_manager: ConfigManager, vocab: Vocabulary, db: Database) -> None:
        super().__init__()
        self.cm = config_manager
        self.vocab = vocab
        self.db = db
        self._worker: Optional[LLMWorker] = None
        self._last_word = ""

        self.setWindowTitle("英语四六级学习助手")
        self.resize(920, 760)
        self._build()
        self._refresh_model_status()

        # 首次启动若未配置模型，自动弹出设置
        if not self.cm.load().is_ready():
            QTimer.singleShot(300, self._open_settings)

    # ------------------------------------------------------------------
    def _build(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # ---- 顶部标题栏 ----
        top = QHBoxLayout()
        title = QLabel("📚 英语四六级学习助手")
        title.setStyleSheet("font-size:18px;font-weight:700;color:#2c3e50;")
        self.model_status = QLabel("")
        self.model_status.setObjectName("hintLabel")
        settings_btn = QPushButton("⚙ 模型设置")
        settings_btn.clicked.connect(self._open_settings)
        top.addWidget(title)
        top.addSpacing(16)
        top.addWidget(self.model_status, 1)
        top.addWidget(settings_btn)
        root.addLayout(top)

        # ---- 标签页 ----
        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 1)

        # 查词页
        search_page = QWidget()
        sp = QVBoxLayout(search_page)
        sp.setContentsMargins(0, 8, 0, 0)
        sp.setSpacing(10)

        search_row = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("输入英文单词，例如 contribute / apple / negotiate")
        self.search_edit.setMinimumHeight(38)
        self.search_edit.returnPressed.connect(self.do_search)
        self.search_btn = QPushButton("查询")
        self.search_btn.setMinimumHeight(38)
        self.search_btn.clicked.connect(self.do_search)
        search_row.addWidget(self.search_edit, 1)
        search_row.addWidget(self.search_btn)
        sp.addLayout(search_row)

        self.status_label = QLabel("提示：输入单词后按回车即可查询。星标来自内置四六级词表。")
        self.status_label.setObjectName("hintLabel")
        sp.addWidget(self.status_label)

        # 卡片滚动区
        self.card = CardWidget(record_error=self._record_error)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.card)
        sp.addWidget(scroll, 1)
        self.tabs.addTab(search_page, "查词")

        # 生词本页
        self.notebook = NotebookWidget(self.db)
        self.notebook.wordSelected.connect(self._load_word_from_notebook)
        self.tabs.addTab(self.notebook, "生词本 / 错题本")
        self.tabs.currentChanged.connect(self._on_tab_changed)

    # ------------------------------------------------------------------
    def _refresh_model_status(self) -> None:
        cfg = self.cm.load()
        if cfg.is_ready():
            self.model_status.setText(f"当前模型：{cfg.model_name}  ·  {cfg.base_url}")
        else:
            self.model_status.setText("尚未配置模型，请点击右上角「模型设置」")

    def _open_settings(self) -> None:
        dlg = SettingsDialog(self.cm, self)
        if dlg.exec():
            self._refresh_model_status()
            self.status_label.setText("模型配置已保存。")

    def _on_tab_changed(self, index: int) -> None:
        if index == 1:
            self.notebook.refresh()

    # ------------------------------------------------------------------
    def do_search(self) -> None:
        word = self.search_edit.text().strip()
        if not word:
            self.status_label.setText("请先输入一个单词。")
            return
        cfg = self.cm.load()
        if not cfg.is_ready():
            QMessageBox.information(self, "需要配置模型", "请先在「模型设置」中填写 API Key、接口地址与模型名称。")
            self._open_settings()
            return

        self._last_word = word
        self._set_busy(True, f"正在查询 “{word}” …")
        self.card.clear()
        self.card.senses_label.setText(
            "<div style='color:#8a97a3;font-size:13pt;padding:40px'>正在生成学习资料，请稍候…</div>"
        )

        self._worker = LLMWorker(cfg, word)
        self._worker.finished.connect(self._on_result)
        self._worker.failed.connect(self._on_failed)
        self._worker.start()

    def _set_busy(self, busy: bool, msg: str = "") -> None:
        self.search_btn.setEnabled(not busy)
        self.search_edit.setEnabled(not busy)
        if msg:
            self.status_label.setText(msg)

    def _on_result(self, data: dict) -> None:
        self._set_busy(False)
        word = (data.get("word") or self._last_word).strip()
        stars = self.vocab.lookup(word)
        self.card.set_data(data, stars)

        # 持久化
        c4 = int(stars.get("cet4_star") or 0)
        c6 = int(stars.get("cet6_star") or 0)
        try:
            self.db.upsert_word(
                word, (data.get("phonetic") or "").strip(), c4, c6,
                json.dumps(data, ensure_ascii=False),
            )
            self.db.add_history(word)
        except Exception as exc:  # noqa: BLE001
            self.status_label.setText(f"保存生词本失败：{exc}")
            return

        if stars.get("found"):
            self.status_label.setText(f"「{word}」查询完成，已加入生词本。")
        else:
            self.status_label.setText(f"「{word}」查询完成（该词未被内置四六级词表收录），已加入生词本。")
        self.notebook.refresh()

    def _on_failed(self, message: str) -> None:
        self._set_busy(False)
        self.card.clear()
        self.card.senses_label.setText(
            f"<div style='color:#c0392b;font-size:12pt;padding:30px'>查询失败：{message}<br><br>"
            "请检查模型设置或网络后，点击「查询」重试。</div>"
        )
        self.status_label.setText(f"查询失败：{message}")

    def _record_error(self, word: str, quiz_type: str, question: str,
                      user_answer: str, correct_answer: str) -> None:
        try:
            self.db.add_error(word, quiz_type, question, user_answer, correct_answer)
        except Exception:  # noqa: BLE001
            pass

    def _load_word_from_notebook(self, word: str) -> None:
        self.tabs.setCurrentIndex(0)
        self.search_edit.setText(word)
        self.do_search()

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._worker is not None and self._worker.isRunning():
            self._worker.quit()
            self._worker.wait(2000)
        try:
            self.db.close()
        except Exception:  # noqa: BLE001
            pass
        super().closeEvent(event)
