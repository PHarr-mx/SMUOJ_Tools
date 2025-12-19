#!/usr/bin/env bash
set -euo pipefail

# Ubuntu/Linux 环境自动化安装脚本
ENV_NAME="${ENV_NAME:-smuoj_tools}"
PY_VER="${PY_VER:-3.12}"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REQ_FILE="${REQ_FILE:-${SCRIPT_DIR}/requirements.txt}"

if ! command -v conda >/dev/null 2>&1; then
  echo "未找到 conda，请先安装 Miniconda/Anaconda。" >&2
  exit 1
fi

if [ ! -f "${REQ_FILE}" ]; then
  echo "未找到 requirements 文件: ${REQ_FILE}" >&2
  exit 1
fi

echo "使用 conda 创建环境: ${ENV_NAME} (python=${PY_VER})"
conda create -y -n "${ENV_NAME}" "python=${PY_VER}" -c conda-forge

echo "安装 pip 依赖..."
conda run -n "${ENV_NAME}" pip install --upgrade pip
conda run -n "${ENV_NAME}" pip install -r "${REQ_FILE}"

echo "完成。使用命令激活环境：conda activate ${ENV_NAME}"

