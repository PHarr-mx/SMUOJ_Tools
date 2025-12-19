@echo off
setlocal enabledelayedexpansion

rem Windows 环境自动化安装脚本
if "%ENV_NAME%"=="" set "ENV_NAME=smuoj_tools"
if "%PY_VER%"=="" set "PY_VER=3.12"

set "SCRIPT_DIR=%~dp0"
if "%REQ_FILE%"=="" set "REQ_FILE=%SCRIPT_DIR%requirements.txt"

where conda >nul 2>nul
if errorlevel 1 (
  echo 未找到 conda，请先安装 Miniconda/Anaconda。
  exit /b 1
)

if not exist "%REQ_FILE%" (
  echo 未找到 requirements 文件: %REQ_FILE%
  exit /b 1
)

echo 使用 conda 创建环境: %ENV_NAME% (python=%PY_VER%)
conda create -y -n "%ENV_NAME%" "python=%PY_VER%" -c conda-forge
if errorlevel 1 exit /b 1

echo 安装 pip 依赖...
conda run -n "%ENV_NAME%" python -m pip install --upgrade pip
if errorlevel 1 exit /b 1
conda run -n "%ENV_NAME%" python -m pip install -r "%REQ_FILE%"
if errorlevel 1 exit /b 1

echo 完成。使用命令激活环境：conda activate %ENV_NAME%
endlocal

