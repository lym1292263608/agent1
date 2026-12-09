"""移动端核心模块测试（不依赖 Kivy：config / vocabulary / database / llm 用本地模拟服务）。"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOBILE = ROOT / "mobile"
sys.path.insert(0, str(MOBILE))

from core.config import ConfigManager, ModelConfig  # noqa: E402
from core.vocabulary import Vocabulary  # noqa: E402
from core.database import Database  # noqa: E402
from core.llm import LLMClient, extract_json, LLMError  # noqa: E402

FAKE = {
    "word": "contribute",
    "phonetic": "/kənˈtrɪbjuːt/",
    "senses": [
        {"pos": "v.", "meaning_cn": "贡献；捐献",
         "forms": {"third_person": "contributes", "present_participle": "contributing",
                   "past": "contributed", "past_participle": "contributed"},
         "examples": [{"en": "Everyone can contribute to society.", "zh": "每个人都能为社会做贡献。"}]}
    ],
    "collocations": [
        {"phrase": "contribute to", "meaning_cn": "有助于；为……做贡献",
         "usage": "to 为介词，后接名词/代词/动名词(v-ing)，不接动词原形。",
         "examples": [{"en": "Exercise contributes to good health.", "zh": "锻炼有助于健康。"}]}
    ],
    "quizzes": {
        "choice": [], "fill": [],
        "collocation": [{"question": "He is used to ___ (get) up early.", "answer": "getting", "hint": "to 为介词"}],
        "translation": [],
    },
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        body = {
            "id": "t", "object": "chat.completion", "created": 0, "model": "m",
            "choices": [{"index": 0,
                         "message": {"role": "assistant", "content": json.dumps(FAKE, ensure_ascii=False)},
                         "finish_reason": "stop"}],
        }
        data = json.dumps(body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main() -> int:
    # 词表
    v = Vocabulary(str(MOBILE / "data" / "cet_vocab.csv"))
    assert len(v) > 500, len(v)
    assert v.lookup("ability")["found"]
    assert v.lookup("achieving")["found"]  # 词形还原
    print("[mobile vocab] OK", len(v))

    # 配置 + 数据库
    with tempfile.TemporaryDirectory() as d:
        cm = ConfigManager(d)
        cm.save(ModelConfig(api_key="sk-x", base_url="https://e/v1", model_name="m"))
        assert ConfigManager(d).load().model_name == "m"
        db = Database(os.path.join(d, "s.db"))
        db.upsert_word("ability", "/x/", 5, 5, "{}")
        db.upsert_word("ability", "/x/", 5, 5, '{"k":1}')
        assert db.count_words() == 1
        db.add_history("ability")
        db.add_error("ability", "collocation", "q", "a", "b")
        assert db.count_errors() == 1
        assert db.list_words()[0]["word"] == "ability"
        db.close()
    print("[mobile config/db] OK")

    # JSON 解析
    assert extract_json('```json\n{"word":"x","senses":[{}]}\n```')["word"] == "x"
    print("[mobile json] OK")

    # LLM（本地模拟服务）
    server = HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    cfg = ModelConfig(api_key="sk-x", base_url=f"http://127.0.0.1:{port}/v1", model_name="m", timeout=15)
    try:
        c = LLMClient(cfg)
        ok, msg = c.test_connection()
        assert ok, msg
        data = c.analyze_word("contribute")
        assert data["word"] == "contribute"
        assert data["collocations"][0]["phrase"] == "contribute to"
        assert data["quizzes"]["collocation"][0]["answer"] == "getting"
    finally:
        server.shutdown()
    print("[mobile llm] OK")

    print("MOBILE CORE TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
