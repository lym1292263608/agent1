"""后端模块冒烟测试（不依赖 GUI / 不联网）。"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.vocabulary import Vocabulary  # noqa: E402
from app.llm_client import extract_json, LLMError, _validate  # noqa: E402
from app.database import Database  # noqa: E402
from app.config_manager import ConfigManager, ModelConfig  # noqa: E402


def test_vocab() -> None:
    v = Vocabulary()
    print(f"[vocab] loaded {len(v)} words")
    assert len(v) > 500, "词表过小"
    r = v.lookup("ability")
    assert r["found"] and r["cet4_star"] >= 4, r
    r2 = v.lookup("bureaucracy")
    assert r2["found"] and r2["cet4_star"] == 0 and r2["cet6_star"] >= 2, r2
    # 词形还原命中
    r3 = v.lookup("achieving")
    assert r3["found"], r3
    r4 = v.lookup("zzzznotaword")
    assert not r4["found"], r4
    print("[vocab] OK", r, r2, r3)


def test_extract_json() -> None:
    fenced = '```json\n{"word": "work", "senses": [{"pos": "n."}]}\n```'
    assert extract_json(fenced)["word"] == "work"

    noisy = 'Sure! Here is the result:\n{"word": "play", "senses": [{"pos": "v."},]}'
    assert extract_json(noisy)["word"] == "play"

    try:
        extract_json("not a json at all")
        raise AssertionError("应当抛出 LLMError")
    except LLMError:
        pass

    _validate({"word": "go", "senses": [{"pos": "v."}]})
    print("[json] OK")


def test_database() -> None:
    with tempfile.TemporaryDirectory() as d:
        db = Database(Path(d) / "t.db")
        db.upsert_word("ability", "/əˈbɪləti/", 5, 5, '{"word":"ability"}')
        db.upsert_word("ability", "/əˈbɪləti/", 5, 5, '{"word":"ability","x":1}')  # 更新
        row = db.get_word("ABILITY")
        assert row and row["cet4_star"] == 5, row
        assert db.count_words() == 1
        db.add_history("ability")
        assert db.recent_history()[0]["word"] == "ability"
        db.add_error("ability", "choice", "q", "A", "B")
        assert db.count_errors() == 1
        words = db.list_words(keyword="abil")
        assert len(words) == 1
        db.delete_word(words[0]["id"])
        assert db.count_words() == 0
        db.close()
    print("[database] OK")


def test_config() -> None:
    with tempfile.TemporaryDirectory() as d:
        cm = ConfigManager(Path(d) / "settings.json")
        assert not cm.config_exists
        cfg = ModelConfig(api_key="sk-1234567890abcdef", base_url="https://x/v1", model_name="m")
        assert cfg.is_ready()
        assert cfg.masked_key().startswith("sk-1")
        cm.save(cfg)
        loaded = ConfigManager(Path(d) / "settings.json").load()
        assert loaded.api_key == cfg.api_key and loaded.model_name == "m"
    print("[config] OK")


if __name__ == "__main__":
    test_vocab()
    test_extract_json()
    test_database()
    test_config()
    print("ALL BACKEND TESTS PASSED")
