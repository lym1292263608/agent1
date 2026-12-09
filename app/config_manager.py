"""配置管理：读写用户自定义的大模型参数（API Key / Base URL / 模型名称）。"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional


from .paths import app_data_dir

# 配置文件放在可写目录：开发时为项目目录；打包成 exe 后为 %APPDATA%\CETStudyHelper
CONFIG_FILE = app_data_dir() / "config" / "settings.json"


@dataclass
class ModelConfig:
    """大模型连接配置。兼容任意 OpenAI 兼容接口。"""

    api_key: str = ""
    base_url: str = "https://api.deepseek.com/v1"
    model_name: str = "deepseek-chat"
    temperature: float = 0.7
    timeout: int = 60

    def is_ready(self) -> bool:
        """是否已填写必要配置（可直接发起请求）。"""
        return bool(self.api_key.strip()) and bool(self.base_url.strip()) and bool(self.model_name.strip())

    def masked_key(self) -> str:
        """脱敏后的 Key，用于界面展示。"""
        key = self.api_key.strip()
        if len(key) <= 8:
            return "*" * len(key)
        return f"{key[:4]}{'*' * (len(key) - 8)}{key[-4:]}"


class ConfigManager:
    """负责配置文件的加载与保存。"""

    def __init__(self, config_file: Optional[Path] = None) -> None:
        self.config_file = Path(config_file) if config_file else CONFIG_FILE
        self.config = ModelConfig()

    def load(self) -> ModelConfig:
        """从磁盘加载配置；文件不存在时返回默认配置。"""
        if not self.config_file.exists():
            self.config = ModelConfig()
            return self.config
        try:
            raw = json.loads(self.config_file.read_text(encoding="utf-8"))
            known = {k: v for k, v in raw.items() if k in ModelConfig.__dataclass_fields__}
            self.config = ModelConfig(**known)
        except (json.JSONDecodeError, OSError, TypeError):
            # 配置损坏时回退默认，避免程序无法启动
            self.config = ModelConfig()
        return self.config

    def save(self, config: ModelConfig) -> None:
        """保存配置到磁盘（自动创建目录）。"""
        self.config = config
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(
            json.dumps(asdict(config), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        # 在类 Unix 系统上尽量收紧文件权限
        try:
            os.chmod(self.config_file, 0o600)
        except OSError:
            pass

    @property
    def config_exists(self) -> bool:
        return self.config_file.exists()
