#!/bin/bash

# 客户评论分析引擎 - 前端部署脚本

echo "====================================="
echo "  客户评论分析引擎 - 前端部署"
echo "====================================="
echo ""

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安装"
    exit 1
fi

echo "✅ Python3 已安装"

# 检查前端文件
if [ ! -f "frontend/index.html" ]; then
    echo "❌ 前端文件不存在"
    exit 1
fi

echo "✅ 前端文件存在"

# 启动HTTP服务器
echo ""
echo "🚀 启动前端服务器..."
echo "📝 访问地址: http://localhost:8000/frontend/index.html"
echo "⏹️  按 Ctrl+C 停止服务器"
echo ""

cd frontend
python3 -m http.server 8000
