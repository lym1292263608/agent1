"""生词本与错题本视图。"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout, QLabel, QLineEdit, QPushButton, QTabWidget, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from ..database import Database
from .card_widget import stars_text

QUIZ_TYPE_LABELS = {"choice": "选择题", "fill": "填空题", "collocation": "搭配用法", "translation": "翻译题"}


class NotebookWidget(QWidget):
    """生词本 + 错题本。双击生词本中的单词发出 wordSelected 信号。"""

    wordSelected = pyqtSignal(str)

    def __init__(self, db: Database, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.db = db
        self._build()
        self.refresh()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        self.tabs = QTabWidget()
        root.addWidget(self.tabs)

        # ---------------- 生词本 ----------------
        words_page = QWidget()
        wl = QVBoxLayout(words_page)
        bar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索生词本…")
        self.search_edit.returnPressed.connect(self.refresh)
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.refresh)
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.refresh)
        del_btn = QPushButton("删除所选")
        del_btn.clicked.connect(self._delete_selected)
        bar.addWidget(self.search_edit, 1)
        bar.addWidget(search_btn)
        bar.addWidget(refresh_btn)
        bar.addWidget(del_btn)
        wl.addLayout(bar)

        self.words_table = QTableWidget(0, 4)
        self.words_table.setHorizontalHeaderLabels(["单词", "四级", "六级", "最近查询"])
        self.words_table.horizontalHeader().setStretchLastSection(True)
        self.words_table.setColumnWidth(0, 160)
        self.words_table.setColumnWidth(1, 120)
        self.words_table.setColumnWidth(2, 120)
        self.words_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.words_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.words_table.cellDoubleClicked.connect(self._on_double_click)
        wl.addWidget(self.words_table)

        self.words_count = QLabel("")
        self.words_count.setObjectName("hintLabel")
        wl.addWidget(self.words_count)

        self.tabs.addTab(words_page, "生词本")

        # ---------------- 错题本 ----------------
        err_page = QWidget()
        el = QVBoxLayout(err_page)
        ebar = QHBoxLayout()
        self.err_refresh = QPushButton("刷新")
        self.err_refresh.clicked.connect(self.refresh)
        ebar.addWidget(QLabel("记录做错的习题，便于针对性复习。"))
        ebar.addStretch(1)
        ebar.addWidget(self.err_refresh)
        el.addLayout(ebar)

        self.err_table = QTableWidget(0, 6)
        self.err_table.setHorizontalHeaderLabels(
            ["单词", "类型", "题目", "你的答案", "正确答案", "时间"]
        )
        self.err_table.horizontalHeader().setStretchLastSection(True)
        self.err_table.setColumnWidth(0, 140)
        self.err_table.setColumnWidth(1, 90)
        self.err_table.setColumnWidth(2, 280)
        self.err_table.setColumnWidth(3, 120)
        self.err_table.setColumnWidth(4, 120)
        self.err_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        el.addWidget(self.err_table)

        self.err_count = QLabel("")
        self.err_count.setObjectName("hintLabel")
        el.addWidget(self.err_count)

        self.tabs.addTab(err_page, "错题本")

    # ------------------------------------------------------------------
    def refresh(self) -> None:
        self._refresh_words()
        self._refresh_errors()

    def _refresh_words(self) -> None:
        keyword = self.search_edit.text().strip()
        rows = self.db.list_words(keyword=keyword)
        self.words_table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            w_item = QTableWidgetItem(row["word"])
            w_item.setData(Qt.ItemDataRole.UserRole, row["id"])
            self.words_table.setItem(r, 0, w_item)

            c4 = int(row.get("cet4_star") or 0)
            c6 = int(row.get("cet6_star") or 0)
            self.words_table.setItem(r, 1, QTableWidgetItem(stars_text(c4) if c4 else "—"))
            self.words_table.setItem(r, 2, QTableWidgetItem(stars_text(c6) if c6 else "—"))
            self.words_table.setItem(r, 3, QTableWidgetItem(row.get("updated_at") or ""))
        self.words_count.setText(f"共 {self.db.count_words()} 个生词（当前显示 {len(rows)} 条）")

    def _refresh_errors(self) -> None:
        rows = self.db.list_errors()
        self.err_table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            self.err_table.setItem(r, 0, QTableWidgetItem(row.get("word") or ""))
            self.err_table.setItem(
                r, 1, QTableWidgetItem(QUIZ_TYPE_LABELS.get(row.get("quiz_type"), row.get("quiz_type")))
            )
            self.err_table.setItem(r, 2, QTableWidgetItem(row.get("question") or ""))
            self.err_table.setItem(r, 3, QTableWidgetItem(row.get("user_answer") or ""))
            self.err_table.setItem(r, 4, QTableWidgetItem(row.get("correct_answer") or ""))
            self.err_table.setItem(r, 5, QTableWidgetItem(row.get("created_at") or ""))
        self.err_count.setText(f"共 {self.db.count_errors()} 条错题记录")

    def _on_double_click(self, row: int, _col: int) -> None:
        item = self.words_table.item(row, 0)
        if item is not None:
            self.wordSelected.emit(item.text())

    def _delete_selected(self) -> None:
        rows = self.words_table.selectionModel().selectedRows()
        if not rows:
            return
        for index in rows:
            item = self.words_table.item(index.row(), 0)
            if item is None:
                continue
            word_id = item.data(Qt.ItemDataRole.UserRole)
            if word_id is not None:
                self.db.delete_word(int(word_id))
        self.refresh()
