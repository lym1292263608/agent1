"""习题区：选择题 / 填空题 / 固定搭配用法填空 / 翻译题，含判分、解析与错题记录。"""

from __future__ import annotations

import html
from typing import Any, Callable, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QButtonGroup, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QRadioButton, QVBoxLayout, QWidget,
)

RecordError = Optional[Callable[[str, str, str, str, str], None]]

_NUMERALS = ["一", "二", "三", "四", "五", "六", "七", "八"]


class QuizWidget(QWidget):
    """根据 quizzes 数据动态构建可交互习题。record_error(word, type, question, user, correct)。"""

    def __init__(self, record_error: RecordError = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.record_error = record_error
        self._word = ""
        self._root = QVBoxLayout(self)
        self._root.setContentsMargins(0, 0, 0, 0)
        self._root.setSpacing(10)

    # ------------------------------------------------------------------
    def load(self, word: str, quizzes: dict[str, Any]) -> None:
        self._word = word
        self._clear()

        title = QLabel("📝 练习巩固")
        title.setObjectName("quizTitle")
        self._root.addWidget(title)

        # 依次收集需要展示的题型，动态编号
        sections: list[tuple[str, str, list[dict[str, Any]]]] = []
        if quizzes.get("choice"):
            sections.append(("选择题（选出与词义相符的选项）", "choice", quizzes["choice"]))
        if quizzes.get("fill"):
            sections.append(("填空题（根据提示填入正确单词或词形）", "fill", quizzes["fill"]))
        if quizzes.get("collocation"):
            sections.append(
                ("固定搭配用法填空（注意介词后的动词形式、搭配介词等）", "collocation", quizzes["collocation"])
            )
        if quizzes.get("translation"):
            sections.append(("翻译题（先自行翻译，再对照参考译文）", "translation", quizzes["translation"]))

        for i, (section_title, qtype, items) in enumerate(sections):
            numeral = _NUMERALS[i] if i < len(_NUMERALS) else str(i + 1)
            self._add_section_title(f"{numeral}、{section_title}")
            for idx, q in enumerate(items, 1):
                if qtype == "choice":
                    self._add_choice(idx, q)
                elif qtype in ("fill", "collocation"):
                    self._add_fill(idx, q, quiz_type=qtype)
                elif qtype == "translation":
                    self._add_translation(idx, q)

    def _clear(self) -> None:
        while self._root.count():
            item = self._root.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
            else:
                sub = item.layout()
                if sub is not None:
                    self._clear_layout(sub)

    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
            else:
                sub = item.layout()
                if sub is not None:
                    self._clear_layout(sub)

    def _add_section_title(self, text: str) -> None:
        lbl = QLabel(text)
        lbl.setObjectName("quizSection")
        lbl.setWordWrap(True)
        self._root.addWidget(lbl)

    # ---------------- 选择题 ----------------
    def _add_choice(self, idx: int, q: dict[str, Any]) -> None:
        box = QFrame()
        box.setObjectName("quizItem")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(6)

        question = (q.get("question") or "").strip()
        ql = QLabel(f"{idx}. {html.escape(question)}")
        ql.setWordWrap(True)
        lay.addWidget(ql)

        options = q.get("options") or []
        group = QButtonGroup(box)
        radios: list[QRadioButton] = []
        for opt in options:
            rb = QRadioButton(str(opt))
            group.addButton(rb)
            radios.append(rb)
            lay.addWidget(rb)

        answer = str(q.get("answer") or "").strip()
        explain = (q.get("explain") or "").strip()

        feedback = QLabel("")
        feedback.setWordWrap(True)
        feedback.setObjectName("quizFeedback")

        submit = QPushButton("提交本题")
        submit.setObjectName("quizSubmit")

        def on_submit() -> None:
            chosen = ""
            for rb in radios:
                if rb.isChecked():
                    chosen = rb.text().strip()
                    break
            if not chosen:
                feedback.setText("<span style='color:#e67e22'>请先选择一个选项。</span>")
                return
            chosen_letter = chosen[0].upper() if chosen else ""
            correct_letter = answer[0].upper() if answer else ""
            ok = chosen_letter == correct_letter
            for rb in radios:
                rb.setEnabled(False)
            if ok:
                feedback.setText("<span style='color:#27ae60'>✔ 回答正确！</span>" +
                                 (f"<br>{html.escape(explain)}" if explain else ""))
            else:
                feedback.setText(
                    f"<span style='color:#c0392b'>✘ 回答错误。正确答案：{html.escape(answer)}</span>"
                    + (f"<br>{html.escape(explain)}" if explain else "")
                )
                if self.record_error:
                    self.record_error(self._word, "choice", question, chosen, answer)
            submit.setEnabled(False)

        submit.clicked.connect(on_submit)
        lay.addWidget(submit)
        lay.addWidget(feedback)
        self._root.addWidget(box)

    # ---------------- 填空题（含固定搭配用法填空） ----------------
    def _add_fill(self, idx: int, q: dict[str, Any], quiz_type: str = "fill") -> None:
        box = QFrame()
        box.setObjectName("quizItem")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(6)

        question = (q.get("question") or "").strip()
        hint = (q.get("hint") or "").strip()
        ql = QLabel(f"{idx}. {html.escape(question)}" + (f"　（{html.escape(hint)}）" if hint else ""))
        ql.setWordWrap(True)
        lay.addWidget(ql)

        row = QHBoxLayout()
        edit = QLineEdit()
        edit.setPlaceholderText("在此输入答案…")
        submit = QPushButton("提交本题")
        submit.setObjectName("quizSubmit")
        row.addWidget(edit, 1)
        row.addWidget(submit)
        lay.addLayout(row)

        answer = str(q.get("answer") or "").strip()
        feedback = QLabel("")
        feedback.setWordWrap(True)
        feedback.setObjectName("quizFeedback")

        def on_submit() -> None:
            user = edit.text().strip()
            if not user:
                feedback.setText("<span style='color:#e67e22'>请先填写答案。</span>")
                return
            ok = user.lower() == answer.lower()
            submit.setEnabled(False)
            edit.setEnabled(False)
            if ok:
                feedback.setText("<span style='color:#27ae60'>✔ 回答正确！</span>")
            else:
                feedback.setText(
                    f"<span style='color:#c0392b'>✘ 回答错误。正确答案："
                    f"{html.escape(answer)}</span>"
                )
                if self.record_error:
                    self.record_error(self._word, quiz_type, question, user, answer)

        submit.clicked.connect(on_submit)
        edit.returnPressed.connect(on_submit)
        lay.addWidget(feedback)
        self._root.addWidget(box)

    # ---------------- 翻译题 ----------------
    def _add_translation(self, idx: int, q: dict[str, Any]) -> None:
        box = QFrame()
        box.setObjectName("quizItem")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(6)

        en = (q.get("en") or "").strip()
        zh = (q.get("zh") or "").strip()

        ql = QLabel(f"{idx}. 翻译：{html.escape(en)}")
        ql.setWordWrap(True)
        lay.addWidget(ql)

        ref = QLabel(f"参考译文：{html.escape(zh)}")
        ref.setWordWrap(True)
        ref.setObjectName("quizRef")
        ref.setVisible(False)
        lay.addWidget(ref)

        btn = QPushButton("显示参考译文")
        btn.setObjectName("quizSubmit")

        def toggle() -> None:
            ref.setVisible(not ref.isVisible())
            btn.setText("隐藏参考译文" if ref.isVisible() else "显示参考译文")

        btn.clicked.connect(toggle)
        lay.addWidget(btn)
        self._root.addWidget(box)
