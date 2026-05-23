# 🎓 AI Tutor MCP

> **让任何 AI 代理成为 K-12 全科家教老师**
> Turn any AI agent into a K-12 tutor for all subjects

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org)
[![MCP](https://img.shields.io/badge/MCP-Model%20Context%20Protocol-6C5CE7)](https://modelcontextprotocol.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![DeepSeek](https://img.shields.io/badge/Powered%20by-DeepSeek-4F46E5)](https://deepseek.com)

---

## ✨ 一句话介绍

**AI Tutor MCP** 是一个 MCP (Model Context Protocol) 服务器，它将完整的**小初高 AI 学习平台** 接入 MCP 生态。任何支持 MCP 的 AI 代理（Claude Code、Cursor、Codex CLI、Hermes Agent 等）都可以通过它辅导学生学习。

## 🎯 为什么需要这个？

| 问题 | 解决 |
|------|------|
| 🤖 AI 代理能做代码，但不懂中国 K-12 教育 | AI Tutor MCP 内置了完整的课程体系 |
| 📚 学生用 AI 常得到不准确的知识 | 每个科目有独立的题库（3579+ 题）和知识库（2943+ 知识点） |
| 👨‍🏫 缺乏针对性辅导 | 9 科专属 AI 老师，覆盖小学到高三 |
| 🔌 集成困难 | 标准 MCP 协议，一行命令接入 |

## 🚀 快速开始

### 安装

```bash
# 1. 克隆仓库
git clone https://github.com/jinlukuan/ai-tutor-mcp.git
cd ai-tutor-mcp

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 API Key（使用 DeepSeek）
cp .env.example .env
# 编辑 .env，填入你的 DEEPSEEK_API_KEY
# 获取地址: https://platform.deepseek.com/api_keys
```

### 启动服务器

```bash
python server.py
```

### 配置到你的 AI 代理

#### Claude Code
```json
{
  "mcpServers": {
    "ai-tutor": {
      "command": "python",
      "args": ["/path/to/server.py"],
      "env": {
        "DEEPSEEK_API_KEY": "your-key-here"
      }
    }
  }
}
```

#### Cursor
设置 → MCP → 添加服务器 → `python /path/to/server.py`

#### Hermes Agent
```bash
hermes mcp add ai-tutor --command "python /path/to/server.py"
```

## 🛠️ 可用工具

| 工具 | 说明 | 参数 |
|------|------|------|
| `list_subjects` | 列出全部 9 个科目 | 无 |
| `list_grades` | 列出某科目下的年级 | `subject: str` |
| `search_questions` | 搜索题目 | `grade_subject_id`, `keyword?`, `limit?` |
| `get_answer` | 获取题目答案 | `question_id: int` |
| `get_knowledge` | 获取知识点列表 | `grade_subject_id`, `limit?` |
| `ask_tutor` | 向 AI 老师提问 | `grade_subject_id`, `question` |
| `grade_student_answer` | 批改学生答案 | `question_id`, `student_answer` |

## 📚 覆盖范围

| 维度 | 覆盖 |
|------|:----:|
| 📖 科目 | 语文、数学、英语、物理、化学、生物、历史、地理、政治（9科） |
| 🏫 年级 | 小学1-6年级、初中1-3年级、高中1-3年级（12个年级） |
| 📝 组合 | 72 个年级×科目组合，每个组合 ≥45 道题 |
| 🎯 题库 | 3579 道题（选择题 1779 + 填空题 1080 + 简答题 720） |
| 📚 知识点 | 2943 个知识点 |
| 🤖 AI 老师 | 9 位学科专属老师，使用 DeepSeek 大模型 |

## 💡 使用示例

```
学生：你能帮我看看这道题吗？三角形内角和是多少度？

AI 代理（通过 ai-tutor-mcp）：
→ 调用 search_questions(grade_subject_id=..., keyword="三角形内角和")
→ 调用 ask_tutor(grade_subject_id=..., question="三角形内角和是多少度？请解释")
→ AI 老师回复：三角形内角和总是 180度！我们可以这样理解...
```

## 🧩 支持的 AI 代理

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview)
- [Cursor](https://cursor.com)
- [Codex CLI](https://github.com/openai/codex)
- [Hermes Agent](https://hermes-agent.nousresearch.com)
- [OpenCode](https://github.com/opencode)
- 任何支持 MCP 协议的 AI 工具

## 📊 数据来源

题库和知识点经过 DeepSeek AI 生成和人工审核，覆盖教育部大纲要求的内容。所有数据存储在 SQLite 数据库中，无需外部服务。

## 🤝 贡献

欢迎 PR！你可以：
- 扩充题库和知识点
- 增加更多题型
- 优化 AI 教学提示词
- 添加更多科目

## 📄 许可证

MIT License

---

<p align="center">
  <b>AI Tutor MCP</b> — 让每个学生都有一个 AI 家教
</p>
