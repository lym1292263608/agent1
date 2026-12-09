# 英语四六级学习助手（PyQt 桌面 Agent）

一个部署在 **PyCharm** 中、开箱即用的英语单词学习桌面应用。输入任意英文单词，自动生成一张
结构化学习卡片：**音标 + 朗读 + 四六级频率星标 + 按词性分区的词义 / 词形变化 / 例句（英汉对照）
+ 选择题 / 填空题 / 翻译题**，并把查过的单词、做错的习题记录在**本地 SQLite 生词本/错题本**中。

> 模型可自由配置：支持 DeepSeek、OpenAI、智谱 GLM、通义千问、Kimi 等任意 **OpenAI 兼容接口**，
> 只需填写你自己的 API Key、接口地址与模型名称。

---

## ✨ 功能特性

- **单词速查**：输入任意单词，一键生成学习资料；支持回车快速查询。
- **词性与词义**：按不同词性（n. / v. / adj. …）分别给出常见中文词义。
- **词形变化**：按词性给出变形，如名词复数 `apple → apples`，动词 `work → works / working / worked / worked`。
- **分义项例句**：每个词义配英文例句 + 中文翻译，语境贴合四六级。
- **常见搭配 / 固定短语**：列出该词常用固定搭配与短语，**说明其语法用法**（如 `contribute to` 后接名词/动名词 v-ing，而非动词原形），并配例句。
- **音标 + 朗读**：单词旁显示音标，点击「🔊 朗读」用系统语音朗读（Windows 自带，无需联网）。
- **四六级频率星标**：内置词表标注该词在四级/六级中的常见度（★★★★★）。
- **三种习题**：选择题、填空题、翻译题，作答后即时判分并显示解析。
- **生词本 / 错题本**：自动保存查询记录；错题入库，双击生词本中的单词即可重新学习。

## 📁 目录结构

```
english_agent/
├── main.py                     # 程序入口（在 PyCharm 中运行此文件）
├── requirements.txt            # 依赖：PyQt6、openai
├── README.md
├── config/settings.json        # 模型配置（首次保存后生成，含你的 API Key，请勿外泄）
├── data/cet_vocab.csv          # 内置四六级词表（word,cet4_star,cet6_star）
├── data/study.db               # SQLite：生词本 / 历史 / 错题（自动创建）
├── app/
│   ├── config_manager.py       # 配置读写
│   ├── vocabulary.py           # 词表加载与星标查询（含简单词形还原）
│   ├── prompts.py              # 提示词（约束模型输出 JSON）
│   ├── llm_client.py           # OpenAI 兼容调用 + JSON 解析容错
│   ├── database.py             # SQLite 存储
│   ├── tts.py                  # Windows 系统语音朗读
│   └── ui/                     # 界面组件
│       ├── main_window.py      # 主窗口
│       ├── card_widget.py      # 学习卡片
│       ├── quiz_widget.py      # 习题
│       ├── settings_dialog.py  # 模型设置
│       ├── notebook_widget.py  # 生词本 / 错题本
│       └── theme.py            # 界面样式
├── tools/
│   ├── build_vocab.py                # 重建内置精选词表
│   └── build_vocab_from_ecdict.py    # （可选）用 ECDICT 生成真实词频星标
└── tests/                      # 冒烟测试（无需联网）
```

## 🧰 环境要求

- Python 3.10+（已在 Python 3.14 上验证）
- Windows（朗读功能依赖系统 SAPI；其他系统上朗读会自动跳过，其余功能正常）
- 可访问所配置大模型接口的网络

## 🚀 在 PyCharm 中安装与运行

1. **打开项目**：`File → Open`，选择本 `english_agent` 目录。
2. **配置解释器**：`Settings → Project → Python Interpreter`，选择你的 Python 3.10+ 解释器。
3. **安装依赖**：打开底部 `Terminal`，执行
   ```bash
   pip install -r requirements.txt
   ```
   （或在 PyCharm 里对 `requirements.txt` 点击 “Install requirements”。）
4. **运行**：右键 `main.py → Run 'main'`。
5. **首次配置**：程序启动会自动弹出「模型设置」，填写你的 API Key / 接口地址 / 模型名称，点「测试连接」确认可用后「保存」。之后可随时点右上角「⚙ 模型设置」修改。

### 常见服务商配置参考

| 服务商 | Base URL | 模型名称（示例） |
| --- | --- | --- |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` |
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` |
| 智谱 GLM | `https://open.bigmodel.cn/api/paas/v4` | `glm-4-flash` |
| 通义千问 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-plus` |
| Kimi (Moonshot) | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` |

> 只要是兼容 OpenAI `chat/completions` 规范的服务，都可使用。

## 📖 使用说明

1. 在「查词」页输入框输入单词，回车或点「查询」。
2. 稍候片刻，卡片会显示：单词、音标、`四级 ★★★★☆ / 六级 ★★★☆☆` 星标、各词性的词义与变形、例句与翻译。
3. 下方是配套习题：选择题、填空题、**固定搭配用法填空**作答后点「提交本题」即时判分（搭配题考察如介词后接 v-ing 还是动词原形等易错点）；翻译题可点「显示参考译文」对照。
4. 查询过的单词自动进入「生词本 / 错题本」标签页；答错的题目自动记录到错题本。
5. 在生词本中**双击某个单词**即可重新查询学习。

## 🔒 数据与隐私

- 所有数据都在本地：配置在 `config/settings.json`，学习记录在 `data/study.db`。
- API Key 仅保存在本地，不会上传到任何第三方（请求只发往你配置的模型接口）。
- `config/settings.json` 与 `data/study.db` 已加入 `.gitignore`，请勿将含 Key 的文件提交或分享。

## ⭐ 四六级星标说明

- 应用内置一份**精选四六级词表** `data/cet_vocab.csv`（约 1600+ 词），开箱即用；星标表示该词在
  对应级别中的常见度。未被收录的词会显示“四六级未收录”，但不影响查词与学习。
- 如需**基于真实语料词频的精确星标**：下载 [ECDICT](https://github.com/skywind3000/ECDICT) 的
  `ecdict.csv`（MIT，© skywind3000）放到 `data/ecdict.csv`，然后运行：
  ```bash
  python tools/build_vocab_from_ecdict.py
  ```
  即可用真实词频重建 `data/cet_vocab.csv`（格式一致，直接覆盖生效）。

## 🧪 测试

无需联网即可运行：

```bash
python tests/smoke_test.py        # 后端：词表 / JSON 解析 / 数据库 / 配置
set QT_QPA_PLATFORM=offscreen && python tests/gui_test.py   # 界面离屏冒烟测试
python tests/llm_server_test.py   # 用本地模拟服务验证 LLM 调用与解析
```

## ❓ 常见问题

- **点击查询没反应 / 提示需要配置模型**：请先在「⚙ 模型设置」填写并保存模型信息。
- **查询失败（401/404/超时）**：检查 API Key 是否正确、Base URL 与模型名称是否匹配服务商；可点「测试连接」定位问题。
- **朗读没有声音**：朗读使用 Windows 系统语音，请确认系统已安装英文语音包；其他操作系统会自动跳过朗读。
- **星标显示“未被收录”**：该词不在内置词表中，可参考上文用 ECDICT 扩充词表。
```
