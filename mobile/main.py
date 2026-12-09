"""英语四六级学习助手 —— 移动端（Kivy）入口。

特性：查词卡片（音标/星标/词义/变形/例句/固定搭配）+ 可交互判分习题
（选择题单选判分、填空/搭配用法输入判分并记错题、翻译显示参考译文）+ 设置 + 生词本。

桌面调试: python main.py
打包 APK: 见 README_MOBILE.md（需 Linux/WSL/Docker 用 buildozer 构建）
"""

from __future__ import annotations

import json
import os
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.radiobutton import RadioButton
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from core import tts
from core.config import ConfigManager, ModelConfig
from core.database import Database
from core.llm import LLMClient, LLMError
from core.vocabulary import Vocabulary

FORM_LABELS = {
    "plural": "复数",
    "third_person": "第三人称单数",
    "present_participle": "现在分词",
    "past": "过去式",
    "past_participle": "过去分词",
    "comparative": "比较级",
    "superlative": "最高级",
}


def esc(text) -> str:
    return str(text).replace("[", "［").replace("]", "］")


def stars_text(n: int) -> str:
    n = max(0, min(5, int(n or 0)))
    return "★" * n + "☆" * (5 - n)


class CETApp(App):
    title = "英语四六级学习助手"

    # ------------------------------------------------------------------ UI
    def build(self):
        self.config_mgr = ConfigManager(self.user_data_dir)
        self.config = self.config_mgr.load()
        self.vocab = Vocabulary()
        self.db = Database(os.path.join(self.user_data_dir, "study.db"))
        self.current_word = ""
        self.current_data = None
        self.current_stars = {"found": False, "cet4_star": 0, "cet6_star": 0}

        root = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6))

        topbar = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        title = Label(text="[b]四六级学习助手[/b]", markup=True, font_size=dp(18))
        settings_btn = Button(text="⚙ 设置", size_hint_x=None, width=dp(78))
        settings_btn.bind(on_release=lambda *_: self.open_settings())
        notebook_btn = Button(text="📒 生词本", size_hint_x=None, width=dp(96))
        notebook_btn.bind(on_release=lambda *_: self.open_notebook())
        topbar.add_widget(title)
        topbar.add_widget(settings_btn)
        topbar.add_widget(notebook_btn)

        search_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        self.word_input = TextInput(multiline=False, hint_text="输入英文单词，如 contribute", font_size=dp(18))
        self.word_input.bind(on_text_validate=lambda *_: self.do_search())
        search_btn = Button(text="查询", size_hint_x=None, width=dp(76))
        search_btn.bind(on_release=lambda *_: self.do_search())
        search_row.add_widget(self.word_input)
        search_row.add_widget(search_btn)

        self.status = Label(text="输入单词后点「查询」", size_hint_y=None, height=dp(22),
                            font_size=dp(13), color=(0.45, 0.5, 0.55, 1))

        scroll = ScrollView()
        self.result_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8))
        self.result_box.bind(minimum_height=self.result_box.setter("height"))
        scroll.add_widget(self.result_box)

        root.add_widget(topbar)
        root.add_widget(search_row)
        root.add_widget(self.status)
        root.add_widget(scroll)

        self._welcome()
        if not self.config.is_ready():
            Clock.schedule_once(lambda dt: self.open_settings(), 0.6)
        return root

    # ------------------------------------------------------------- helpers
    def _welcome(self) -> None:
        self.result_box.clear_widgets()
        self.result_box.add_widget(self._content_label(
            "👋 欢迎使用！\n\n输入一个英文单词并点击「查询」，即可获得：\n"
            "· 音标与四六级频率星标\n· 各词性的词义、词形变化\n· 分义项例句（英汉对照）\n"
            "· 常见固定搭配与用法说明\n· 可作答的选择题 / 填空 / 搭配用法 / 翻译练习"
        ))

    def _content_label(self, text: str) -> Label:
        lbl = Label(markup=True, text=text, size_hint_y=None, valign="top", halign="left")
        lbl.bind(width=lambda inst, w: inst.setter("text_size")(inst, (w, None)))
        lbl.bind(texture_size=lambda inst, ts: inst.setter("height")(inst, ts[1]))
        return lbl

    # ------------------------------------------------------------- search
    def do_search(self) -> None:
        word = self.word_input.text.strip()
        if not word:
            self.status.text = "请先输入一个单词"
            return
        cfg = self.config_mgr.load()
        if not cfg.is_ready():
            self.status.text = "请先在「设置」中配置模型"
            self.open_settings()
            return

        self.current_word = word
        self.status.text = f"正在查询 “{word}” …"
        self.result_box.clear_widgets()
        self.result_box.add_widget(self._content_label("[color=888888]正在生成学习资料，请稍候…[/color]"))

        def work():
            try:
                data = LLMClient(cfg).analyze_word(word)
                Clock.schedule_once(lambda dt: self._on_result(word, data), 0)
            except LLMError as exc:
                msg = str(exc)
                Clock.schedule_once(lambda dt: self._on_error(msg), 0)
            except Exception as exc:  # noqa: BLE001
                msg = f"未知错误：{exc}"
                Clock.schedule_once(lambda dt: self._on_error(msg), 0)

        threading.Thread(target=work, daemon=True).start()

    def _on_result(self, word: str, data: dict) -> None:
        word = (data.get("word") or word).strip()
        stars = self.vocab.lookup(word)
        self.current_word = word
        self.current_data = data
        self.current_stars = stars
        try:
            self.db.upsert_word(
                word, (data.get("phonetic") or "").strip(),
                int(stars.get("cet4_star") or 0), int(stars.get("cet6_star") or 0),
                json.dumps(data, ensure_ascii=False),
            )
            self.db.add_history(word)
        except Exception:  # noqa: BLE001
            pass
        self.status.text = f"「{word}」查询完成，已加入生词本"
        self._render_result()

    def _on_error(self, message: str) -> None:
        self.status.text = f"查询失败：{message}"
        self.result_box.clear_widgets()
        self.result_box.add_widget(self._content_label(
            f"[color=ff0000]查询失败：{esc(message)}[/color]\n\n请检查模型设置或网络后重试。"
        ))

    # ------------------------------------------------------------- render
    def _render_result(self) -> None:
        data = self.current_data
        self.result_box.clear_widgets()

        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        speak_btn = Button(text="🔊 朗读", size_hint_x=None, width=dp(96))
        speak_btn.bind(on_release=lambda *_: tts.speak_async(self.current_word))
        again = Button(text="重新查询", size_hint_x=None, width=dp(100))
        again.bind(on_release=lambda *_: self.do_search())
        actions.add_widget(speak_btn)
        actions.add_widget(again)
        self.result_box.add_widget(actions)

        self.result_box.add_widget(self._content_label(self._build_markup(data, self.current_stars)))
        self._render_quiz(data.get("quizzes") or {})

    def _build_markup(self, data: dict, stars: dict) -> str:
        parts: list[str] = []
        parts.append(f"[b][size=26]{esc(data.get('word', ''))}[/size][/b]   [i]{esc(data.get('phonetic', ''))}[/i]")
        if stars.get("found"):
            c4 = int(stars.get("cet4_star") or 0)
            c6 = int(stars.get("cet6_star") or 0)
            c4t = stars_text(c4) if c4 > 0 else "—"
            c6t = stars_text(c6) if c6 > 0 else "—"
            parts.append(f"[color=cc0000]四级 {c4t}[/color]    [color=1565c0]六级 {c6t}[/color]")
        else:
            parts.append("[color=999999]四六级未收录[/color]")

        for sense in data.get("senses") or []:
            parts.append("")
            parts.append(f"[b][color=2980b9][size=18]{esc(sense.get('pos', ''))}[/size][/color][/b]  {esc(sense.get('meaning_cn', ''))}")
            forms = sense.get("forms") or {}
            if isinstance(forms, dict) and forms:
                bits = [f"{FORM_LABELS.get(k, k)}: {esc(v)}" for k, v in forms.items() if v and str(v).strip()]
                if bits:
                    parts.append("  [color=8e44ad]变形： " + "  |  ".join(bits) + "[/color]")
            for ex in sense.get("examples") or []:
                parts.append(f"  · {esc(ex.get('en', ''))}")
                parts.append(f"    [color=777777]{esc(ex.get('zh', ''))}[/color]")

        collocations = data.get("collocations") or []
        if collocations:
            parts.append("")
            parts.append("[b][color=8e44ad][size=18]🔗 常见搭配 / 固定短语[/size][/color][/b]")
            for c in collocations:
                parts.append("")
                meaning = esc(c.get("meaning_cn") or c.get("meaning") or "")
                parts.append(f"[b][color=e64a19]{esc(c.get('phrase', ''))}[/color][/b]  {meaning}")
                usage = esc(c.get("usage", ""))
                if usage:
                    parts.append(f"  [color=16a085]用法：{usage}[/color]")
                for ex in c.get("examples") or []:
                    parts.append(f"  · {esc(ex.get('en', ''))}")
                    parts.append(f"    [color=777777]{esc(ex.get('zh', ''))}[/color]")
        return "\n".join(parts)

    # ------------------------------------------------------------- quizzes
    def _render_quiz(self, quizzes: dict) -> None:
        sections = [
            ("choice", "一、选择题（选出与词义相符的选项）"),
            ("fill", "二、填空题"),
            ("collocation", "三、固定搭配用法填空"),
            ("translation", "四、翻译题"),
        ]
        if not any(quizzes.get(k) for k, _ in sections):
            return
        self.result_box.add_widget(self._content_label("[b][color=2c3e50][size=18]📝 练习巩固[/size][/color][/b]"))
        for key, title in sections:
            items = quizzes.get(key) or []
            if not items:
                continue
            self.result_box.add_widget(self._content_label(f"[b]{title}[/b]"))
            for i, q in enumerate(items, 1):
                if key == "choice":
                    self._add_choice(i, q)
                elif key in ("fill", "collocation"):
                    self._add_fill(i, q, key)
                else:
                    self._add_translation(i, q)

    def _add_choice(self, idx: int, q: dict) -> None:
        box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(2))
        box.bind(minimum_height=box.setter("height"))
        box.add_widget(self._content_label(f"{idx}. {esc(q.get('question', ''))}"))

        group = f"choice_{idx}_{id(q)}"
        radios: list[RadioButton] = []
        for opt in q.get("options") or []:
            rb = RadioButton(text=str(opt), group=group, size_hint_y=None, height=dp(34))
            radios.append(rb)
            box.add_widget(rb)

        feedback = self._content_label("")
        submit = Button(text="提交本题", size_hint_y=None, height=dp(40), size_hint_x=None, width=dp(110))

        def on_submit(*_):
            chosen = next((r for r in radios if r.state == "down"), None)
            if chosen is None:
                feedback.text = "[color=e67e22]请先选择一个选项[/color]"
                return
            cl = chosen.text.strip()[:1].upper()
            ans = str(q.get("answer", "")).strip()
            al = ans[:1].upper() if ans else ""
            for r in radios:
                r.disabled = True
            submit.disabled = True
            if cl == al:
                explain = q.get("explain", "")
                feedback.text = "[color=27ae60]✔ 回答正确！[/color]" + (f"\n[color=7f8c8d]{esc(explain)}[/color]" if explain else "")
            else:
                feedback.text = f"[color=c0392b]✘ 回答错误。正确答案：{esc(ans)}[/color]"
                try:
                    self.db.add_error(self.current_word, "choice", q.get("question", ""), chosen.text, ans)
                except Exception:  # noqa: BLE001
                    pass

        submit.bind(on_release=on_submit)
        box.add_widget(submit)
        box.add_widget(feedback)
        self.result_box.add_widget(box)

    def _add_fill(self, idx: int, q: dict, qtype: str) -> None:
        box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(2))
        box.bind(minimum_height=box.setter("height"))
        hint = q.get("hint", "")
        line = f"{idx}. {esc(q.get('question', ''))}" + (f"（{esc(hint)}）" if hint else "")
        box.add_widget(self._content_label(line))

        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        answer = str(q.get("answer", "")).strip()
        ti = TextInput(multiline=False, hint_text="输入答案…", font_size=dp(16))
        btn = Button(text="提交", size_hint_x=None, width=dp(72))
        row.add_widget(ti)
        row.add_widget(btn)
        feedback = self._content_label("")

        def on_submit(*_):
            user = ti.text.strip()
            if not user:
                feedback.text = "[color=e67e22]请先填写答案[/color]"
                return
            ok = user.lower() == answer.lower()
            ti.disabled = True
            btn.disabled = True
            if ok:
                feedback.text = "[color=27ae60]✔ 回答正确！[/color]"
            else:
                feedback.text = f"[color=c0392b]✘ 回答错误。正确答案：{esc(answer)}[/color]"
                try:
                    self.db.add_error(self.current_word, qtype, q.get("question", ""), user, answer)
                except Exception:  # noqa: BLE001
                    pass

        btn.bind(on_release=on_submit)
        ti.bind(on_text_validate=on_submit)
        box.add_widget(row)
        box.add_widget(feedback)
        self.result_box.add_widget(box)

    def _add_translation(self, idx: int, q: dict) -> None:
        box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(2))
        box.bind(minimum_height=box.setter("height"))
        box.add_widget(self._content_label(f"{idx}. 翻译：{esc(q.get('en', ''))}"))
        ref = self._content_label("")
        btn = Button(text="显示参考译文", size_hint_y=None, height=dp(38), size_hint_x=None, width=dp(150))

        def toggle(*_):
            if ref.text:
                ref.text = ""
                btn.text = "显示参考译文"
            else:
                ref.text = f"[color=27ae60]参考译文：{esc(q.get('zh', ''))}[/color]"
                btn.text = "隐藏参考译文"

        btn.bind(on_release=toggle)
        box.add_widget(btn)
        box.add_widget(ref)
        self.result_box.add_widget(box)

    # ------------------------------------------------------------- settings
    def open_settings(self) -> None:
        cfg = self.config_mgr.load()
        content = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(10))
        grid = GridLayout(cols=1, spacing=dp(2), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))

        def field(label_text, value, password=False):
            grid.add_widget(Label(text=label_text, size_hint_y=None, height=dp(22), halign="left", valign="middle"))
            ti = TextInput(text=value, multiline=False, password=password, size_hint_y=None, height=dp(42))
            grid.add_widget(ti)
            return ti

        key_ti = field("API Key", cfg.api_key, password=True)
        base_ti = field("接口地址 Base URL", cfg.base_url)
        model_ti = field("模型名称", cfg.model_name)

        result_lbl = Label(text="", size_hint_y=None, height=dp(30), font_size=dp(13))
        btns = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        test_btn = Button(text="测试连接")
        save_btn = Button(text="保存")
        cancel_btn = Button(text="取消")
        btns.add_widget(test_btn)
        btns.add_widget(save_btn)
        btns.add_widget(cancel_btn)
        content.add_widget(grid)
        content.add_widget(result_lbl)
        content.add_widget(btns)

        popup = Popup(title="模型设置", content=content, size_hint=(0.92, 0.85))

        def current():
            return ModelConfig(api_key=key_ti.text.strip(), base_url=base_ti.text.strip(),
                               model_name=model_ti.text.strip(), temperature=cfg.temperature, timeout=cfg.timeout)

        def on_test(*_):
            c = current()
            if not c.is_ready():
                result_lbl.text = "请填写完整 Key / 地址 / 模型名"
                return
            result_lbl.text = "测试中…"

            def w():
                ok, msg = LLMClient(c).test_connection()
                Clock.schedule_once(lambda dt: setattr(result_lbl, "text", msg), 0)

            threading.Thread(target=w, daemon=True).start()

        def on_save(*_):
            c = current()
            if not c.is_ready():
                result_lbl.text = "请填写完整 Key / 地址 / 模型名"
                return
            self.config_mgr.save(c)
            self.config = c
            self.status.text = "模型配置已保存"
            popup.dismiss()

        test_btn.bind(on_release=on_test)
        save_btn.bind(on_release=on_save)
        cancel_btn.bind(on_release=lambda *_: popup.dismiss())
        popup.open()

    def open_notebook(self) -> None:
        rows = self.db.list_words(limit=200)
        lines = [f"[b]生词本[/b]  共 {self.db.count_words()} 词 · 错题 {self.db.count_errors()} 条", ""]
        if not rows:
            lines.append("[color=999999]还没有查询记录。[/color]")
        for r in rows:
            c4 = int(r.get("cet4_star") or 0)
            c6 = int(r.get("cet6_star") or 0)
            star = f"  四{stars_text(c4)} 六{stars_text(c6)}" if (c4 or c6) else ""
            lines.append(f"[b]{esc(r.get('word', ''))}[/b]{star}   [color=999999]{esc(r.get('updated_at', ''))}[/color]")

        scroll = ScrollView()
        inner = BoxLayout(orientation="vertical", size_hint_y=None)
        inner.bind(minimum_height=inner.setter("height"))
        inner.add_widget(self._content_label("\n".join(lines)))
        scroll.add_widget(inner)

        Popup(title="生词本", content=scroll, size_hint=(0.92, 0.85)).open()

    def on_stop(self):
        try:
            self.db.close()
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    try:
        from kivy.config import Config
        Config.set("graphics", "width", "420")
        Config.set("graphics", "height", "820")
    except Exception:  # noqa: BLE001
        pass
    CETApp().run()
