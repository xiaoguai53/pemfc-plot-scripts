@echo off
chcp 65001 >nul
title 燃料电池数据分析工具

:: 检测Python环境
python --version >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_CMD=python
    goto :install
)

if exist "..\.venv\Scripts\python.exe" (
    set PYTHON_CMD=..\.venv\Scripts\python.exe
    goto :install
)

echo [错误] 未找到Python，请先安装Python 3.7+
pause
exit /b 1

:install
:: 检查并安装依赖
%PYTHON_CMD% -m pip show matplotlib >nul 2>&1
if %errorlevel% neq 0 (
    echo 正在安装依赖包...
    %PYTHON_CMD% -m pip install matplotlib numpy pandas openpyxl
    if %errorlevel% neq 0 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)

:: 启动程序
echo 正在启动程序...
%PYTHON_CMD% fuel_cell_analyzer.py
