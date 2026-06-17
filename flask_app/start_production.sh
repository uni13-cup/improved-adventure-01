#!/bin/bash
# Linux/Mac 生产环境一键启动脚本

echo "====================================="
echo " 🚀 太极健康系统 - 生产环境启动"
echo "====================================="
echo ""

# 检查前端是否已构建
if [ ! -f "static/dist/index.html" ]; then
    echo "❌ 错误：前端未构建！"
    echo ""
    echo "请先运行构建脚本："
    echo "  ./build.sh"
    echo ""
    exit 1
fi

echo "✅ 前端构建已存在"

# 检查 gunicorn 是否安装
if ! python -c "import gunicorn" 2>/dev/null; then
    echo "📦 安装 gunicorn 服务器..."
    pip install gunicorn
fi

echo ""
echo "====================================="
echo " 🎯 启动生产服务器"
echo "====================================="
echo ""
echo "配置："
echo "  - 服务器：Gunicorn"
echo "  - 工作进程：4"
echo "  - 线程：2（每个进程）"
echo "  - 地址：0.0.0.0:5000"
echo "  - 日志：access.log"
echo ""
echo "访问地址："
echo "  - 本机：http://localhost:5000"
echo "  - 局域网：http://$(hostname -I | awk '{print $1}'):5000"
echo ""
echo "按 Ctrl+C 停止服务器"
echo "====================================="
echo ""

# 启动生产服务器
gunicorn -w 4 -b 0.0.0.0:5000 --threads=2 --access-logfile access.log deploy:app
