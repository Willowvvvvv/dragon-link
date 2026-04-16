#!/bin/bash
# Dragon Link 一键安装脚本
# 用法: curl -sL <url> | bash  或  bash setup.sh

set -e

echo "=== Dragon Link 安装 ==="

# 检查 Python3
if ! command -v python3 &>/dev/null; then
    echo "错误: 需要 Python 3.9+"
    exit 1
fi

cd ~/project 2>/dev/null || mkdir -p ~/project && cd ~/project

# 克隆或更新
if [ -d "dragon-link" ]; then
    echo "已存在，更新中..."
    cd dragon-link && git pull 2>/dev/null || true
else
    echo "正在克隆..."
    git clone https://github.com/woolong/dragon-link.git 2>/dev/null || {
        echo "无 git 仓库，请手动复制项目到 ~/project/dragon-link/"
        exit 1
    }
    cd dragon-link
fi

# 创建虚拟环境
if [ ! -d ".venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv .venv
fi

echo "安装依赖..."
.venv/bin/pip install -q websockets pynput faster-whisper psutil python-dotenv numpy

# 获取本机 IP
MY_IP=$(ipconfig getifaddr en0 2>/dev/null || hostname -I 2>/dev/null | awk '{print $1}')
echo ""
echo "=== 安装完成 ==="
echo "本机 IP: $MY_IP"
echo ""
echo "启动命令:"
echo "  cd ~/project/dragon-link && .venv/bin/python -m server --no-gui"
echo ""
echo "首次使用需授权辅助功能:"
echo "  系统设置 → 隐私与安全 → 辅助功能 → 添加终端/Python"
echo ""
echo "如设备 config.py 中 SERVER_HOST 不是 $MY_IP，需要更新"
