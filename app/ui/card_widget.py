"""结构化学习卡片：单词 / 音标 / 朗读 / 星标 / 按词性分区的词义·变形·例句 / 固定搭配。"""

from __future__ import annotations

import html
from typing import Any, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from .. import tts

FORM_LABELS = {
    "plural": "复数",
    "third_person": "第三人称单数",
    "present_participle": "现在分词",
    "past": "过去式",
    "past_participle": "过去分词",
    "comparative": "比较级",
    "superlative": "最高级",
}


def stars_text(n: int) -> str:
    n = max(0, min(5, int(n or 0)))
    return "★" * n + "☆" * (5 - n)


class CardWidget(QWidget):
    """展示单个单词的学习卡片。"""

    def __init__(self, record_error=None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.record_error = record_error
        self._word = ""
        self._quiz = None
        self._build()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(12)

        # ---- 顶部标题行 ----
        header = QFrame()
        header.setObjectName("cardHeader")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(20, 16, 20, 16)
        hl.setSpacing(14)

        self.word_label = QLabel("")
        f = QFont()
        f.setPointSize(24)
        f.setBold(True)
        self.word_label.setFont(f)

        self.phonetic_label = QLabel("")
        self.phonetic_label.setObjectName("phonetic")

        self.speak_btn = QPushButton("🔊 朗读")
        self.speak_btn.setObjectName("speakBtn")
        self.speak_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.speak_btn.clicked.connect(self._on_speak)

        self.star_label = QLabel("")
        self.star_label.setObjectName("starLabel")

        hl.addWidget(self.word_label)
        hl.addWidget(self.phonetic_label)
        hl.addWidget(self.speak_btn)
        hl.addStretch(1)
        hl.addWidget(self.star_label)
        root.addWidget(header)

        # ---- 词义 / 变形 / 例句 ----
        self.senses_label = QLabel("")
        self.senses_label.setTextFormat(Qt.TextFormat.RichText)
        self.senses_label.setWordWrap(True)
        self.senses_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.senses_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        root.addWidget(self.senses_label)

        # ---- 固定搭配 / 常用短语 ----
        self.collocations_label = QLabel("")
        self.collocations_label.setTextFormat(Qt.TextFormat.RichText)
        self.collocations_label.setWordWrap(True)
        self.collocations_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.collocations_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        root.addWidget(self.collocations_label)

        # ---- 习题容器 ----
        self.quiz_holder = QWidget()
        self.quiz_layout = QVBoxLayout(self.quiz_holder)
        self.quiz_layout.setContentsMargins(0, 8, 0, 0)
        root.addWidget(self.quiz_holder)
        root.addStretch(1)

    # ------------------------------------------------------------------
    def clear(self) -> None:
        self._word = ""
        self.word_label.setText("")
        self.phonetic_label.setText("")
        self.star_label.setText("")
        self.senses_label.setText("")
        self.collocations_label.setText("")
        self._replace_quiz(None)

    def _on_speak(self) -> None:
        if self._word:
            tts.speak_async(self._word)

    def _replace_quiz(self, widget: Optional[QWidget]) -> None:
        while self.quiz_layout.count():
            item = self.quiz_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        self._quiz = widget
        if widget is not None:
            self.quiz_layout.addWidget(widget)

    # ------------------------------------------------------------------
    def set_data(self, data: dict[str, Any], stars: dict[str, Any]) -> None:
        """用模型返回数据 + 本地星标渲染卡片。"""
        self._word = (data.get("word") or "").strip()
        self.word_label.setText(html.escape(self._word) or "—")
        phonetic = (data.get("phonetic") or "").strip()
        self.phonetic_label.setText(html.escape(phonetic))
        self.star_label.setText(self._stars_html(stars))
        self.senses_label.setText(self._build_senses_html(data))
        self.collocations_label.setText(self._build_collocations_html(data))

        # 构建习题
        from .quiz_widget import QuizWidget  # 延迟导入避免循环

        quizzes = data.get("quizzes") or {}
        if any(quizzes.get(k) for k in ("choice", "fill", "collocation", "translation")):
            quiz = QuizWidget(self.record_error, parent=self)
            quiz.load(self._word, quizzes)
            self._replace_quiz(quiz)
        else:
            self._replace_quiz(None)

    @staticmethod
    def _stars_html(stars: dict[str, Any]) -> str:
        if not stars or not stars.get("found"):
            return "<span style='color:#999'>四六级未收录</span>"
        c4 = int(stars.get("cet4_star") or 0)
        c6 = int(stars.get("cet6_star") or 0)
        c4_txt = stars_text(c4) if c4 > 0 else "—"
        c6_txt = stars_text(c6) if c6 > 0 else "—"
        return (
            f"<span style='color:#c0392b'>四级 {c4_txt}</span>&nbsp;&nbsp;"
            f"<span style='color:#2471a3'>六级 {c6_txt}</span>"
        )

    @staticmethod
    def _build_senses_html(data: dict[str, Any]) -> str:
        parts: list[str] = []
        for sense in data.get("senses") or []:
            pos = html.escape((sense.get("pos") or "").strip())
            meaning = html.escape((sense.get("meaning_cn") or "").strip())
            parts.append(
                "<div style='margin-top:10px;'>"
                f"<span style='font-size:15pt;font-weight:bold;color:#2c3e50'>{pos}</span>"
                f"&nbsp;&nbsp;<span style='font-size:12pt;color:#34495e'>{meaning}</span>"
                "</div>"
            )

            # 变形
            forms = sense.get("forms") or {}
            if isinstance(forms, dict) and forms:
                form_bits = []
                for key, val in forms.items():
                    if val is None or str(val).strip() == "":
                        continue
                    label = FORM_LABELS.get(key, key)
                    form_bits.append(
                        f"<b>{html.escape(str(label))}</b>: {html.escape(str(val))}"
                    )
                if form_bits:
                    parts.append(
                        "<div style='margin:4px 0 4px 14px;color:#8e44ad'>"
                        "变形： " + "　|　".join(form_bits) + "</div>"
                    )

            # 例句
            examples = sense.get("examples") or []
            if examples:
                parts.append("<div style='margin:2px 0 6px 14px;'>")
                for ex in examples:
                    en = html.escape((ex.get("en") or "").strip())
                    zh = html.escape((ex.get("zh") or "").strip())
                    parts.append(
                        "<div style='margin:6px 0;'>"
                        f"<span style='color:#2c3e50'>· {en}</span><br>"
                        f"<span style='color:#7f8c8d'>&nbsp;&nbsp;{zh}</span>"
                        "</div>"
                    )
                parts.append("</div>")

        if not parts:
            return "<span style='color:#999'>暂无释义</span>"
        return "".join(parts)

    @staticmethod
    def _build_collocations_html(data: dict[str, Any]) -> str:
        """渲染固定搭配/常用短语区块（含用法说明与例句）。"""
        collocations = data.get("collocations") or []
        if not collocations:
            return ""

        parts = [
            "<div style='margin-top:16px;border-top:1px dashed #d5dbe0;padding-top:12px;'>"
            "<span style='font-size:13.5pt;font-weight:bold;color:#8e44ad'>"
            "🔗 常见搭配 / 固定短语</span></div>"
        ]
        for col in collocations:
            phrase = html.escape((col.get("phrase") or "").strip())
            meaning = html.escape(
                (col.get("meaning_cn") or col.get("meaning") or "").strip()
            )
            usage = html.escape((col.get("usage") or "").strip())

            head = [
                "<div style='margin:12px 0 4px 4px;'>",
                f"<span style='font-weight:bold;color:#c0392b;font-size:12.5pt'>{phrase}</span>",
            ]
            if meaning:
                head.append(f"&nbsp;&nbsp;<span style='color:#34495e'>{meaning}</span>")
            head.append("</div>")
            parts.extend(head)

            if usage:
                parts.append(
                    "<div style='margin:2px 0 4px 18px;color:#16a085'>"
                    f"<b>用法：</b>{usage}</div>"
                )

            examples = col.get("examples") or []
            if examples:
                parts.append("<div style='margin:2px 0 6px 18px;'>")
                for ex in examples:
                    en = html.escape((ex.get("en") or "").strip())
                    zh = html.escape((ex.get("zh") or "").strip())
                    parts.append(
                        "<div style='margin:4px 0;'>"
                        f"<span style='color:#2c3e50'>· {en}</span><br>"
                        f"<span style='color:#7f8c8d'>&nbsp;&nbsp;{zh}</span>"
                        "</div>"
                    )
                parts.append("</div>")

        return "".join(parts)
