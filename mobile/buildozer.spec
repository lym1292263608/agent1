[app]

# 应用显示名称（中文）
title = 英语四六级学习助手

# 包名（安卓唯一标识，可自行改成你的域名倒序）
package.name = cetvocab
package.domain = org.example

# 源码目录：buildozer 在 mobile/ 目录下执行
source.dir = .
# 需要打包进 apk 的文件类型（务必包含 csv 词表）
source.include_exts = py,png,jpg,kv,atlas,csv,txt,json
# 显式包含词表数据
source.include_patterns = data/*.csv

version = 1.0.0

# 依赖：Kivy + plyer(朗读)。sqlite3 由 python-for-android 内置。
requirements = python3,kivy,plyer

orientation = portrait
fullscreen = 0

# 需要联网访问大模型接口
android.permissions = INTERNET,ACCESS_NETWORK_STATE

# 目标/最低 SDK（首次构建会自动下载对应 SDK/NDK）
android.api = 33
android.minapi = 21
# 不显式指定 NDK，交给 buildozer-action 自动选择匹配版本，避免版本不匹配导致失败
# 只打 arm64 可显著缩短构建时间；需要兼容老设备再放开 armeabi-v7a
android.archs = arm64-v8a

# 自动同意 SDK 许可
android.accept_sdk_license = True

# 应用图标与启动图
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png

[buildozer]
log_level = 2
warn_on_root = 1
