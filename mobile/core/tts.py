"""移动端朗读：使用 plyer 的 TTS（Android 原生语音）；不可用时静默跳过。"""

from __future__ import annotations

import threading


def speak(word: str) -> None:
    word = (word or "").strip()
    if not word:
        return
    try:
        from plyer import tts  # 延迟导入，桌面/打包缺失时不影响主流程
        tts.speak(message=word)
    except Exception:  # noqa: BLE001
        pass


def speak_async(word: str) -> None:
    threading.Thread(target=speak, args=(word,), daemon=True).start()
