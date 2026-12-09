"""用本地模拟的 OpenAI 兼容服务器，端到端验证 LLMClient 的请求与解析。"""

from __future__ import annotations

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config_manager import ModelConfig  # noqa: E402
from app.llm_client import LLMClient  # noqa: E402

FAKE = {
    "word": "contribute",
    "phonetic": "/kənˈtrɪbjuːt/",
    "senses": [
        {"pos": "v.", "meaning_cn": "贡献；捐献", "forms": {"third_person": "contributes",
         "present_participle": "contributing", "past": "contributed", "past_participle": "contributed"},
         "examples": [{"en": "Everyone can contribute to society.", "zh": "每个人都能为社会做贡献。"}]}
    ],
    "collocations": [
        {"phrase": "contribute to", "meaning_cn": "有助于；为……做贡献",
         "usage": "to 为介词，后接名词/代词/动名词(v-ing)，不接动词原形。",
         "examples": [{"en": "Regular exercise contributes to good health.", "zh": "经常锻炼有助于身体健康。"}]}
    ],
    "quizzes": {"choice": [], "fill": [],
                "collocation": [{"question": "He is used to ___ (get) up early.", "answer": "getting", "hint": "be used to 中 to 为介词，后接动名词"}],
                "translation": []},
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # 静默
        pass

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        _ = self.rfile.read(length)
        body = {
            "id": "chatcmpl-test",
            "object": "chat.completion",
            "created": 0,
            "model": "test-model",
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": json.dumps(FAKE, ensure_ascii=False)},
                "finish_reason": "stop",
            }],
            "usage": {"prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20},
        }
        data = json.dumps(body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main() -> int:
    server = HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()

    cfg = ModelConfig(
        api_key="sk-test-dummy",
        base_url=f"http://127.0.0.1:{port}/v1",
        model_name="test-model",
        timeout=15,
    )

    try:
        client = LLMClient(cfg)
        ok, msg = client.test_connection()
        assert ok, msg
        print("[llm] test_connection:", msg)

        data = client.analyze_word("contribute")
        assert data["word"] == "contribute", data
        assert data["senses"][0]["pos"] == "v."
        assert data["senses"][0]["forms"]["past"] == "contributed"
        assert data["collocations"][0]["phrase"] == "contribute to"
        assert "动名词" in data["collocations"][0]["usage"]
        assert data["quizzes"]["collocation"][0]["answer"] == "getting"
        print("[llm] analyze_word OK ->", data["word"], "| senses:", len(data["senses"]))
    finally:
        server.shutdown()

    print("LLM END-TO-END TEST PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
