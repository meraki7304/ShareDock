@echo off
setlocal EnableExtensions
chcp 65001 >nul
title ShareDock 一键打包
cd /d "%~dp0"

set "NO_PAUSE=0"
if /I "%~1"=="--no-pause" set "NO_PAUSE=1"

echo ========================================
echo   ShareDock 单文件一键打包工具
echo ========================================
echo.

echo [1/4] 检查项目文件...
if not exist "server.py" (
    echo [错误] 找不到入口文件 server.py
    goto :fail
)
if not exist "ui.py" (
    echo [错误] 找不到界面文件 ui.py
    goto :fail
)
if not exist "icon.ico" (
    echo [错误] 找不到图标文件 icon.ico
    goto :fail
)

echo [2/4] 检查目标文件占用...
if not exist "dist\ShareDock.exe" goto :check_env
2>nul (>>"dist\ShareDock.exe" call )
if not errorlevel 1 goto :check_env

echo 检测到 dist\ShareDock.exe 正在被占用，尝试自动关闭旧进程...
powershell -NoProfile -NonInteractive -Command "Get-Process -Name ShareDock -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue" >nul 2>&1
ping -n 2 127.0.0.1 >nul
2>nul (>>"dist\ShareDock.exe" call )
if errorlevel 1 (
    echo [错误] 无法覆盖 dist\ShareDock.exe，文件仍被占用，请退出托盘中的 ShareDock 后重试。
    goto :fail
)

:check_env
echo [3/4] 检测打包环境...
set "UV_CMD="
where uv >nul 2>&1
if not errorlevel 1 (
    set "UV_CMD=uv"
) else if exist "%USERPROFILE%\.local\bin\uv.exe" (
    set "UV_CMD=%USERPROFILE%\.local\bin\uv.exe"
)

echo [4/4] 正在打包 ShareDock.exe（约 20 秒 - 2 分钟，请耐心等待）...
echo.
if defined UV_CMD (
    "%UV_CMD%" run pyinstaller --noconfirm --clean --onefile --noconsole --hidden-import pystray._win32 --icon icon.ico --add-data "icon.ico;." --name ShareDock server.py
) else if exist ".venv\Scripts\pyinstaller.exe" (
    echo 未检测到 uv，已自动使用本地 .venv\Scripts\pyinstaller.exe 打包...
    ".venv\Scripts\pyinstaller.exe" --noconfirm --clean --onefile --noconsole --hidden-import pystray._win32 --icon icon.ico --add-data "icon.ico;." --name ShareDock server.py
) else (
    echo [错误] 未检测到 uv，也未找到 .venv\Scripts\pyinstaller.exe。
    echo 请先安装 uv（https://docs.astral.sh/uv/）后重新运行本脚本。
    goto :fail
)
if errorlevel 1 goto :fail

if not exist "dist\ShareDock.exe" (
    echo [错误] 打包命令已结束，但未生成 dist\ShareDock.exe。
    goto :fail
)

if exist "build" rmdir /s /q "build" >nul 2>&1

for %%A in ("dist\ShareDock.exe") do set "EXE_BYTES=%%~zA"
set /a "EXE_KB=EXE_BYTES / 1024"
set /a "EXE_MB_X10=(EXE_KB * 10 + 512) / 1024"
set /a "EXE_MB_INT=EXE_MB_X10 / 10"
set /a "EXE_MB_DEC=EXE_MB_X10 %% 10"

echo.
echo ========================================
echo   打包完成！
echo   文件位置: %~dp0dist\ShareDock.exe
echo   文件大小: %EXE_MB_INT%.%EXE_MB_DEC% MB
echo ========================================
echo 把这个单文件 exe 拷到任意 Windows 电脑双击即可使用。
echo 数据与接收目录默认位于: %USERPROFILE%\.sharedock\files
echo.
if "%NO_PAUSE%"=="0" pause
exit /b 0

:fail
echo.
echo ========================================
echo   打包失败，请检查上方错误信息
echo ========================================
echo.
if "%NO_PAUSE%"=="0" pause
exit /b 1
