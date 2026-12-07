@echo off
chcp 936 >nul
cd /d "%~dp0"
title 数途 · 智能匹配度诊断系统

echo.
echo   ============================================
echo      数途 · 智能匹配度诊断系统
echo   ============================================
echo.

set "VENV=%~dp0.venv"
set "PY=%VENV%\Scripts\python.exe"
set "MIRROR=https://pypi.tuna.tsinghua.edu.cn/simple"

if exist "%PY%" goto check_deps

echo   [1/3] 首次运行，正在创建运行环境（约 1-2 分钟）...
set "BOOTPY="
where py >nul 2>nul
if not errorlevel 1 set "BOOTPY=py -3"
if not defined BOOTPY (
    where python >nul 2>nul
    if not errorlevel 1 set "BOOTPY=python"
)
if not defined BOOTPY goto no_python

%BOOTPY% -m venv "%VENV%"
if not exist "%PY%" goto venv_fail

:check_deps
"%PY%" -c "import streamlit, pandas, numpy, pyarrow, plotly" >nul 2>nul
if errorlevel 1 goto install
echo   [2/3] 依赖已就绪
goto run

:install
echo   [2/3] 正在安装依赖（首次约 1-2 分钟，请耐心等待）...
"%PY%" -m pip install --disable-pip-version-check --timeout 30 --retries 3 -i "%MIRROR%" -r "%~dp0requirements.txt"
if errorlevel 1 goto pip_retry2
goto installed

:pip_retry2
echo.
echo   清华镜像不可用，改用默认源重试...
"%PY%" -m pip install --disable-pip-version-check --timeout 30 --retries 3 -r "%~dp0requirements.txt"
if errorlevel 1 goto pip_fail

:installed
echo.
echo   依赖安装完成。

:run
set "PORT=8501"
netstat -ano | findstr /c:":8501" | findstr /c:"LISTENING" >nul
if not errorlevel 1 set "PORT=8502"
echo   [3/3] 正在启动，浏览器会自动打开 http://localhost:%PORT%
echo         关闭本窗口或按 Ctrl+C 即可停止服务。
echo.

"%VENV%\Scripts\streamlit.exe" run "%~dp0app.py" --server.port %PORT% --browser.gatherUsageStats false

echo.
echo   服务已停止。
echo.
pause
exit /b 0

:no_python
echo   [X] 没有找到 Python。
echo       请到 https://www.python.org/downloads/ 安装 Python 3.10 或更高版本，
echo       安装时勾选 "Add python.exe to PATH"，装好后重新双击本文件。
echo.
pause
exit /b 1

:venv_fail
echo   [X] 创建运行环境失败。
echo       可手动在本目录执行：python -m venv .venv
echo.
pause
exit /b 1

:pip_fail
echo   [X] 依赖安装失败，通常是网络访问不了 pypi 源。
echo       可手动重试（在本目录打开命令行执行）：
echo         .venv\Scripts\python.exe -m pip install -r requirements.txt -i %MIRROR%
echo.
pause
exit /b 1
