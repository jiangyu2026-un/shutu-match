@echo off
chcp 936 >nul
cd /d "%~dp0"
title 岗位采集 · 人社局招聘公告爬虫

echo.
echo   ============================================
echo     岗位采集 · 人社局招聘公告爬虫
echo   ============================================
echo.

set "VENV=%~dp0.venv"
set "PY=%VENV%\Scripts\python.exe"
set "MIRROR=https://pypi.tuna.tsinghua.edu.cn/simple"

if exist "%PY%" goto check_deps

echo   [1/3] 首次运行，正在创建运行环境（约 2-3 分钟）...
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
"%PY%" -c "import requests, bs4, pandas, openpyxl, xlrd" >nul 2>nul
if errorlevel 1 goto install
echo   [2/3] 依赖已就绪
goto run

:install
echo   [2/3] 正在安装依赖（首次约 2-3 分钟）...
"%PY%" -m pip install --disable-pip-version-check --timeout 30 --retries 3 -i "%MIRROR%" -r "%~dp0requirements.txt"
if errorlevel 1 (
    echo.
    echo   清华镜像不可用，改用默认源重试...
    "%PY%" -m pip install --disable-pip-version-check --timeout 30 --retries 3 -r "%~dp0requirements.txt"
)
echo.
echo   依赖安装完成。

:run
echo   [3/3] 开始抓取（每条约 1.2 秒间隔，请勿关闭窗口）
echo.
"%PY%" crawl_jobs.py --cities 上海 广州 深圳 杭州 南京 --pages 2 --limit 15

echo.
echo   完成。结果在 data\crawled_jobs.csv
echo.
pause
exit /b 0

:no_python
echo   [X] 没有找到 Python。
echo       请到 https://www.python.org/downloads/ 安装 Python 3.10+，
echo       安装时勾选 "Add python.exe to PATH"，装好后重新双击本文件。
echo.
pause
exit /b 1

:venv_fail
echo   [X] 创建运行环境失败。可手动在本目录执行：python -m venv .venv
echo.
pause
exit /b 1