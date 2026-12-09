"""GUI 离屏冒烟测试：构建主窗口，喂入模拟数据，验证卡片渲染/生词本写入/错题记录。"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PyQt6.QtWidgets import QApplication, QLabel  # noqa: E402

from app.config_manager import ConfigManager, ModelConfig  # noqa: E402
from app.database import Database  # noqa: E402
from app.vocabulary import Vocabulary  # noqa: E402
from app.ui.main_window import MainWindow  # noqa: E402

FAKE = {
    "word": "work",
    "phonetic": "/wɜːrk/",
    "senses": [
        {
            "pos": "n.",
            "meaning_cn": "工作；职业",
            "forms": {"plural": "works"},
            "examples": [{"en": "He found work in the city.", "zh": "他在城里找到了工作。"}],
        },
        {
            "pos": "v.",
            "meaning_cn": "工作；运转",
            "forms": {
                "third_person": "works",
                "present_participle": "working",
                "past": "worked",
                "past_participle": "worked",
            },
            "examples": [{"en": "She works hard.", "zh": "她工作努力。"}],
        },
    ],
    "collocations": [
        {
            "phrase": "work out",
            "meaning_cn": "锻炼；解决；算出",
            "usage": "作“锻炼”时不及物；作“解决/算出”时后接名词或宾语从句。",
            "examples": [{"en": "I work out every morning.", "zh": "我每天早上锻炼。"}],
        },
        {
            "phrase": "work on",
            "meaning_cn": "从事；致力于；改善",
            "usage": "on 为介词，后接名词/代词/动名词(v-ing)，不接动词原形。",
            "examples": [{"en": "She is working on improving her English.", "zh": "她在努力提高英语。"}],
        },
    ],
    "quizzes": {
        "choice": [
            {
                "question": "Which word is closest in meaning to 'work'?",
                "options": ["A. job", "B. rest", "C. sleep", "D. play"],
                "answer": "A",
                "explain": "work 作名词表示工作，与 job 最接近。",
            }
        ],
        "fill": [{"question": "She ___ in a hospital.", "answer": "works", "hint": "工作（第三人称单数）"}],
        "collocation": [{"question": "She is working on ___ (improve) her English.", "answer": "improving", "hint": "work on 中 on 为介词，后接动名词"}],
        "translation": [{"en": "I work every day.", "zh": "我每天都工作。"}],
    },
}


def main() -> int:
    app = QApplication.instance() or QApplication(sys.argv)

    with tempfile.TemporaryDirectory() as d:
        cfg_path = Path(d) / "settings.json"
        cm = ConfigManager(cfg_path)
        cm.save(ModelConfig(api_key="sk-test-1234567890", base_url="https://example.com/v1", model_name="test-model"))

        db = Database(Path(d) / "study.db")
        vocab = Vocabulary()

        win = MainWindow(cm, vocab, db)
        win.show()
        app.processEvents()

        # 模拟一次成功的查询结果回调
        win.search_edit.setText("work")
        win._last_word = "work"
        win._on_result(FAKE)
        app.processEvents()

        assert win.card._word == "work", win.card._word
        assert "work" in win.card.word_label.text()
        assert win.card._quiz is not None, "习题未构建"
        col_text = win.card.collocations_label.text()
        assert "work out" in col_text and "work on" in col_text, "固定搭配未渲染"
        assert "动名词" in col_text, "固定搭配用法说明未渲染"
        sec_labels = [w.text() for w in win.card._quiz.findChildren(QLabel)]
        assert any("固定搭配用法填空" in t for t in sec_labels), "搭配用法题未渲染"
        assert db.count_words() == 1, db.count_words()
        assert db.recent_history()[0]["word"] == "work"

        # 模拟一道错题记录
        win._record_error("work", "choice", "q", "B", "A")
        assert db.count_errors() == 1

        # 无习题的数据也应正常渲染
        win._on_result({"word": "apple", "phonetic": "/ˈæpl/", "senses": [{"pos": "n.", "meaning_cn": "苹果", "forms": {"plural": "apples"}, "examples": []}], "quizzes": {}})
        app.processEvents()
        assert win.card._word == "apple"
        assert db.count_words() == 2

        # 生词本刷新
        win.notebook.refresh()
        app.processEvents()
        assert win.notebook.words_table.rowCount() == 2, win.notebook.words_table.rowCount()

        win.close()
        app.processEvents()

    print("GUI SMOKE TEST PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
