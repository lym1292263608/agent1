# 移动端（Android APK）构建说明

本目录是把桌面版功能用 **Kivy** 重写的移动端版本：查词卡片（音标/星标/词义/变形/例句/固定搭配）、四类习题（含「固定搭配用法填空」）、设置与生词本，全部复用同一套提示词与后端逻辑。

> ⚠️ **重要前提**：`buildozer` 只能在 **Linux** 环境打包 APK，**Windows 无法直接构建**。请用 **WSL2(Ubuntu)**、**Linux 主机** 或 **Docker**。首次构建需联网下载 Android SDK/NDK（约数 GB，30–60 分钟）。

## 一、先在本机（桌面）调试界面（可选）
```bash
pip install kivy plyer
cd mobile
python main.py
```
桌面调试时会模拟手机竖屏；正式打包见下。

## 二、在 WSL2 / Ubuntu 上构建 APK（推荐）

### 1. 安装系统依赖（Ubuntu 22.04/24.04）
```bash
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip \
  autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev \
  libtinfo5 cmake libffi-dev libssl-dev
```

### 2. 安装 buildozer
```bash
pip3 install --user buildozer cython
# 如提示 buildozer 不在 PATH，加入：
export PATH="$HOME/.local/bin:$PATH"
```

### 3. 构建（在 `mobile/` 目录下）
```bash
cd mobile
buildozer -v android debug
```
- 首次会下载 Android SDK/NDK 与依赖，耗时较长；
- 成功后 APK 位于 **`mobile/bin/*.apk`**。

### 4. 安装到手机
把 `bin/*.apk` 传到手机（数据线/网盘/微信），在手机上点击安装（需允许「安装未知来源应用」）。

### 5. 首次使用
打开 App → 右上角 **⚙ 设置** → 填写你自己的 **API Key / 接口地址 / 模型名称** → 保存，即可开始查词。

## 三、用 Docker 构建（不想装 WSL 环境时）
在 `english_agent` 目录下（PowerShell 或 bash）：
```bash
docker run --rm -v "$PWD/mobile":/home/user/hostcwd kivy/buildozer -v android debug
```
APK 仍输出到 `mobile/bin/`。

## 四、常见问题
- **中文显示为方块**：安卓系统自带中文字体，正常可显示；仅个别桌面调试环境可能缺字体，不影响手机。
- **构建报缺 sqlite3**：`python-for-android` 默认带 sqlite3；若个别版本报错，在 `buildozer.spec` 的 `requirements` 末尾加 `,sqlite3` 再重试。
- **无法联网/401/404**：在 App「设置」里用「测试连接」定位；确认手机能访问你填的接口地址。
- **安装被拦截**：安卓设置里允许该来源安装。
- **想改应用名/包名**：编辑 `buildozer.spec` 的 `title`、`package.name`、`package.domain`。

## 六、用 GitHub Actions 云端自动构建 APK（推荐，无需本地环境）

仓库已内置 `.github/workflows/build-apk.yml`。把项目 push 到 GitHub 后：
1. 打开仓库的 **Actions** 标签页，选择 **Build Android APK**；
2. 点 **Run workflow**（或直接 push 自动触发）；
3. 等待约 20–40 分钟（首次含下载 Android SDK/NDK）；
4. 构建完成后，在该次运行页面底部 **Artifacts** 下载 `CETStudyHelper-apk`（zip），解压得到 `.apk`，传到手机安装即可。

> 提示：后续构建会命中缓存，速度更快；`mobile/` 下的图标、词表会自动打包进去。

## 五、目录说明
```
mobile/
├── main.py            # Kivy 应用入口（界面 + 交互）
├── buildozer.spec     # 打包配置
├── data/cet_vocab.csv # 内置四六级词表（随包分发）
└── core/              # 纯标准库后端（可跨平台复用）
    ├── config.py      # 模型配置（存应用私有目录）
    ├── prompts.py     # 提示词（含固定搭配/搭配用法题）
    ├── vocabulary.py  # 词表与星标
    ├── database.py    # SQLite 生词本/错题
    ├── llm.py         # urllib 调 OpenAI 兼容接口（不依赖 openai SDK）
    └── tts.py         # plyer 朗读（Android 原生 TTS）
```
