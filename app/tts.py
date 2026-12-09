"""语音朗读：调用 Windows 系统语音（SAPI）朗读单词，无需额外依赖。"""

from __future__ import annotations

import os
import subprocess
import threading

_IS_WINDOWS = os.name == "nt"

# 通过环境变量传词，避免命令行拼接导致的注入/转义问题
_PS_SCRIPT = (
    "Add-Type -AssemblyName System.Speech;"
    "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer;"
    "$s.Rate = 0;"
    "$s.Speak($env:CET_SPEAK_WORD);"
)


def speak(word: str) -> None:
    """同步朗读一个单词（阻塞直到读完或超时）。"""
    word = (word or "").strip()
    if not word:
        return

    if _IS_WINDOWS:
        env = os.environ.copy()
        env["CET_SPEAK_WORD"] = word
        try:
            subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command", _PS_SCRIPT],
                env=env,
                capture_output=True,
                timeout=20,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except Exception:  # noqa: BLE001 - 朗读失败不影响主流程
            pass
        return

    # 非 Windows 平台的尽力而为方案
    try:
        subprocess.run(["say", word], capture_output=True, timeout=15)
    except Exception:  # noqa: BLE001
        pass


def speak_async(word: str) -> None:
    """在后台线程朗读，避免阻塞界面。"""
    threading.Thread(target=speak, args=(word,), daemon=True).start()
