# 打包桌面版为 Windows 单文件 exe
# 用法：在项目根目录（english_agent）PowerShell 中执行：  ./build_windows_exe.ps1
$ErrorActionPreference = "Stop"

Write-Host "[1/3] 安装/更新 PyInstaller ..."
python -m pip install --upgrade pyinstaller

Write-Host "[2/3] 开始打包（首次较慢，需几分钟）..."
$iconArg = @()
if (Test-Path "assets/app_icon.ico") {
    $iconArg = @("--icon", "assets/app_icon.ico")
}

python -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name "CETStudyHelper" `
    --add-data "data/cet_vocab.csv;data" `
    @iconArg `
    main.py

Write-Host "[3/3] 完成！可执行文件位于: dist\CETStudyHelper.exe"
Write-Host "提示：首次运行会在 %APPDATA%\CETStudyHelper 下生成配置与生词本。"
