"""模型配置对话框：填写 API Key / Base URL / 模型名称，并支持测试连接。"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout,
    QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QSpinBox, QVBoxLayout,
    QWidget,
)

from ..config_manager import ConfigManager, ModelConfig
from ..llm_client import LLMClient

PRESETS = {
    "自定义": None,
    "DeepSeek": ("https://api.deepseek.com/v1", "deepseek-chat"),
    "OpenAI": ("https://api.openai.com/v1", "gpt-4o-mini"),
    "智谱 GLM": ("https://open.bigmodel.cn/api/paas/v4", "glm-4-flash"),
    "通义千问": ("https://dashscope.aliyuncs.com/compatible-mode/v1", "qwen-plus"),
    "Kimi (Moonshot)": ("https://api.moonshot.cn/v1", "moonshot-v1-8k"),
}


class _TestWorker(QThread):
    done = pyqtSignal(bool, str)

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        self.config = config

    def run(self) -> None:
        ok, msg = LLMClient(self.config).test_connection()
        self.done.emit(ok, msg)


class SettingsDialog(QDialog):
    def __init__(self, config_manager: ConfigManager, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.cm = config_manager
        self._worker: Optional[_TestWorker] = None
        self.setWindowTitle("模型设置")
        self.setMinimumWidth(520)
        self._build()
        self._load_into_fields(self.cm.load())

    # ------------------------------------------------------------------
    def _build(self) -> None:
        root = QVBoxLayout(self)

        tip = QLabel(
            "填写任意兼容 OpenAI 接口的服务（如 DeepSeek、OpenAI、智谱、通义千问等）。\n"
            "API Key 仅保存在本地 config/settings.json，不会上传。"
        )
        tip.setWordWrap(True)
        tip.setObjectName("hintLabel")
        root.addWidget(tip)

        form = QFormLayout()
        form.setSpacing(10)

        self.preset_combo = QComboBox()
        self.preset_combo.addItems(list(PRESETS.keys()))
        self.preset_combo.currentTextChanged.connect(self._apply_preset)
        form.addRow("服务商快捷填充", self.preset_combo)

        self.key_edit = QLineEdit()
        self.key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.key_edit.setPlaceholderText("sk-...")
        key_row = QHBoxLayout()
        key_row.addWidget(self.key_edit, 1)
        self.show_key = QCheckBox("显示")
        self.show_key.toggled.connect(self._toggle_key_echo)
        key_row.addWidget(self.show_key)
        key_widget = QWidget()
        key_widget.setLayout(key_row)
        form.addRow("API Key", key_widget)

        self.base_edit = QLineEdit()
        self.base_edit.setPlaceholderText("https://api.deepseek.com/v1")
        form.addRow("接口地址 Base URL", self.base_edit)

        self.model_edit = QLineEdit()
        self.model_edit.setPlaceholderText("deepseek-chat")
        form.addRow("模型名称", self.model_edit)

        self.temp_spin = QDoubleSpinBox()
        self.temp_spin.setRange(0.0, 2.0)
        self.temp_spin.setSingleStep(0.1)
        form.addRow("温度 (temperature)", self.temp_spin)

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(5, 300)
        self.timeout_spin.setSuffix(" 秒")
        form.addRow("超时时间", self.timeout_spin)

        root.addLayout(form)

        test_row = QHBoxLayout()
        self.test_btn = QPushButton("测试连接")
        self.test_btn.clicked.connect(self._on_test)
        self.test_result = QLabel("")
        self.test_result.setWordWrap(True)
        test_row.addWidget(self.test_btn)
        test_row.addWidget(self.test_result, 1)
        root.addLayout(test_row)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("保存")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("取消")
        buttons.accepted.connect(self._on_save)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    def _toggle_key_echo(self, checked: bool) -> None:
        self.key_edit.setEchoMode(
            QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
        )

    def _apply_preset(self, name: str) -> None:
        preset = PRESETS.get(name)
        if preset:
            base, model = preset
            self.base_edit.setText(base)
            self.model_edit.setText(model)

    def _load_into_fields(self, cfg: ModelConfig) -> None:
        self.key_edit.setText(cfg.api_key)
        self.base_edit.setText(cfg.base_url)
        self.model_edit.setText(cfg.model_name)
        self.temp_spin.setValue(float(cfg.temperature))
        self.timeout_spin.setValue(int(cfg.timeout))

    def _current_config(self) -> ModelConfig:
        return ModelConfig(
            api_key=self.key_edit.text().strip(),
            base_url=self.base_edit.text().strip(),
            model_name=self.model_edit.text().strip(),
            temperature=round(self.temp_spin.value(), 2),
            timeout=int(self.timeout_spin.value()),
        )

    # ------------------------------------------------------------------
    def _on_test(self) -> None:
        cfg = self._current_config()
        if not cfg.is_ready():
            self.test_result.setText("<span style='color:#c0392b'>请先填写完整的 Key / 地址 / 模型名。</span>")
            return
        self.test_btn.setEnabled(False)
        self.test_result.setText("<span style='color:#7f8c8d'>正在测试连接…</span>")
        self._worker = _TestWorker(cfg)
        self._worker.done.connect(self._on_test_done)
        self._worker.start()

    def _on_test_done(self, ok: bool, msg: str) -> None:
        color = "#27ae60" if ok else "#c0392b"
        self.test_result.setText(f"<span style='color:{color}'>{msg}</span>")
        self.test_btn.setEnabled(True)

    def _on_save(self) -> None:
        cfg = self._current_config()
        if not cfg.is_ready():
            QMessageBox.warning(self, "提示", "API Key、接口地址、模型名称均不能为空。")
            return
        self.cm.save(cfg)
        self.accept()

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._worker is not None and self._worker.isRunning():
            self._worker.quit()
            self._worker.wait(2000)
        super().closeEvent(event)
