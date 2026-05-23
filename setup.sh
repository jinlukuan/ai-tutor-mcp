#!/bin/bash
set -e

echo "🚀 正在安装 AI Tutor MCP..."

# Check Python
if ! command -v python3 &>/dev/null; then
    echo "❌ 需要 Python 3.10+"
    exit 1
fi

# Install deps
echo "📦 安装依赖..."
pip install -r requirements.txt -q

# Setup .env
if [ ! -f .env ]; then
    cp .env.example .env
    echo "⚠️  请编辑 .env 文件，填入你的 DEEPSEEK_API_KEY"
    echo "   获取地址: https://platform.deepseek.com/api_keys"
fi

echo ""
echo "✅ 安装完成！"
echo ""
echo "启动服务器:"
echo "  python server.py"
echo ""
echo "配置到 Claude Code:"
echo '  echo '"'"'{"mcpServers":{"ai-tutor":{"command":"python","args":["'"$(pwd)"'/server.py"],"env":{"DEEPSEEK_API_KEY":"sk-xxx"}}}}'"'"' > ~/.claude/mcp.json'
echo ""
echo "祝学习愉快！🎓"
