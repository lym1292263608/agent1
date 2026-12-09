"""移动端配置管理（存于 Android 应用私有目录）。"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass


@dataclass
class ModelConfig:
    api_key: str = ""
    base_url: str = "https://api.deepseek.com/v1"
    model_name: str = "deepseek-chat"
    temperature: float = 0.7
    timeout: int = 60

    def is_ready(self) -> bool:
        return bool(self.api_key.strip()) and bool(self.base_url.strip()) and bool(self.model_name.strip())


class ConfigManager:
    def __init__(self, config_dir: str) -> None:
        self.config_dir = config_dir
        self.path = os.path.join(config_dir, "settings.json")
        self.config = ModelConfig()

    def load(self) -> ModelConfig:
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                known = {k: v for k, v in raw.items() if k in ModelConfig.__dataclass_fields__}
                self.config = ModelConfig(**known)
        except Exception:  # noqa: BLE001
            self.config = ModelConfig()
        return self.config

    def save(self, config: ModelConfig) -> None:
        self.config = config
        os.makedirs(self.config_dir, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(asdict(config), f, ensure_ascii=False, indent=2)
