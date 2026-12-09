"""桌面端 LLM 客户端：纯标准库 urllib 调用任意 OpenAI 兼容接口（便于打包成 exe）。"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from typing import Any

from .config_manager import ModelConfig
from .prompts import SYSTEM_PROMPT, build_user_prompt


class LLMError(Exception):
    pass


def _strip_code_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9]*\s*", "", text)
        text = re.sub(r"\s*```\s*$", "", text)
    return text.strip()


def extract_json(text: str) -> dict[str, Any]:
    if not text or not text.strip():
        raise LLMError("模型返回为空，请重试。")
    cleaned = _strip_code_fence(text)
    try:
        data = json.loads(cleaned)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = cleaned[start:end + 1]
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            fixed = re.sub(r",\s*([}\]])", r"\1", candidate)
            try:
                return json.loads(fixed)
            except json.JSONDecodeError:
                pass
    raise LLMError("模型返回内容无法解析为 JSON，请点击重试。")


def _validate(data: dict[str, Any]) -> None:
    if not isinstance(data, dict):
        raise LLMError("模型返回格式不正确。")
    if not data.get("word"):
        raise LLMError("模型返回缺少 word 字段，请重试。")
    if not isinstance(data.get("senses"), list) or not data["senses"]:
        raise LLMError("模型返回缺少词义信息，请重试。")


class LLMClient:
    def __init__(self, config: ModelConfig) -> None:
        self.config = config

    def _endpoint(self) -> str:
        url = self.config.base_url.strip().rstrip("/")
        if url.endswith("/chat/completions"):
            return url
        return url + "/chat/completions"

    def _post(self, payload: dict) -> str:
        if not self.config.is_ready():
            raise LLMError("尚未配置模型，请先在「设置」中填写 API Key、接口地址与模型名称。")
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self._endpoint(),
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.config.api_key.strip()}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.config.timeout) as resp:
                return resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            body = ""
            try:
                body = exc.read().decode("utf-8", "replace")
            except Exception:  # noqa: BLE001
                pass
            raise LLMError(_map_http(exc.code, body)) from exc
        except urllib.error.URLError as exc:
            raise LLMError(f"无法连接到服务器，请检查接口地址与网络：{getattr(exc, 'reason', exc)}") from exc
        except Exception as exc:  # noqa: BLE001
            raise LLMError(f"请求失败：{exc}") from exc

    def analyze_word(self, word: str) -> dict[str, Any]:
        word = (word or "").strip()
        if not word:
            raise LLMError("请输入要查询的单词。")
        payload = {
            "model": self.config.model_name.strip(),
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_prompt(word)},
            ],
            "temperature": self.config.temperature,
            "stream": False,
        }
        raw = self._post(payload)
        try:
            obj = json.loads(raw)
            content = obj["choices"][0]["message"]["content"]
        except (json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
            raise LLMError("模型返回结构异常，请重试。") from exc
        data = extract_json(content or "")
        _validate(data)
        return data

    def test_connection(self) -> tuple[bool, str]:
        payload = {
            "model": self.config.model_name.strip(),
            "messages": [{"role": "user", "content": "ping"}],
            "temperature": 0,
            "max_tokens": 5,
            "stream": False,
        }
        try:
            self._post(payload)
            return True, "连接成功，模型可正常响应。"
        except LLMError as exc:
            return False, str(exc)


def _map_http(code: int, body: str) -> str:
    if code == 401:
        return "API Key 无效或未授权（401）。"
    if code == 404:
        return "接口地址或模型名称不正确（404）。"
    if code == 429:
        return "请求过于频繁或额度不足（429）。"
    if 500 <= code < 600:
        return f"服务端错误（{code}），请稍后重试。"
    snippet = (body or "").strip().replace("\n", " ")[:160]
    return f"请求失败（{code}）：{snippet}" if snippet else f"请求失败（{code}）。"
