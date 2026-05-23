"""
ai-tutor-mcp: K-12 AI Tutor MCP Server
把 AI 学习平台接入 MCP 协议，让任何 AI 代理都能辅导学生学习
"""

import os
import json
import sqlite3
import httpx
from typing import Any
from mcp.server.fastmcp import FastMCP

# === Configuration ===
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DB_PATH = os.environ.get("DB_PATH", os.path.expanduser("~/ai-learning-platform/backend/ai_learning_platform.db"))

# Subject name mapping
SUBJECT_NAMES = {
    "yuwen": "语文", "shuxue": "数学", "yingyu": "英语",
    "wuli": "物理", "huaxue": "化学", "shengwu": "生物",
    "lishi": "历史", "dili": "地理", "zhengzhi": "政治"
}

SUBJECT_KEYS = {v: k for k, v in SUBJECT_NAMES.items()}

GRADE_NAMES = {
    "xiaoxue1": "小学一年级", "xiaoxue2": "小学二年级", "xiaoxue3": "小学三年级",
    "xiaoxue4": "小学四年级", "xiaoxue5": "小学五年级", "xiaoxue6": "小学六年级",
    "chuzhong1": "初一", "chuzhong2": "初二", "chuzhong3": "初三",
    "gaozhong1": "高一", "gaozhong2": "高二", "gaozhong3": "高三"
}

# Create MCP server
mcp = FastMCP("ai-tutor")


# === Database Helpers ===
def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# === MCP Tools ===

@mcp.tool()
def list_subjects() -> str:
    """列出所有可用的科目（语文、数学、英语、物理、化学、生物、历史、地理、政治）"""
    return json.dumps({
        "subjects": [
            {"id": "yuwen", "name": "语文"},
            {"id": "shuxue", "name": "数学"},
            {"id": "yingyu", "name": "英语"},
            {"id": "wuli", "name": "物理"},
            {"id": "huaxue", "name": "化学"},
            {"id": "shengwu", "name": "生物"},
            {"id": "lishi", "name": "历史"},
            {"id": "dili", "name": "地理"},
            {"id": "zhengzhi", "name": "政治"},
        ]
    }, ensure_ascii=False)


@mcp.tool()
def list_grades(subject: str) -> str:
    """列出某个科目下的所有年级
    
    Args:
        subject: 科目ID (yuwen, shuxue, yingyu, wuli, huaxue, shengwu, lishi, dili, zhengzhi)
    """
    conn = get_db()
    rows = conn.execute("""
        SELECT gs.id, g.name as grade_key, g.display_name 
        FROM grade_subject gs
        JOIN grades g ON gs.grade_id = g.id
        JOIN subjects s ON gs.subject_id = s.id
        WHERE s.name = ?
        ORDER BY g.id
    """, (subject,)).fetchall()
    conn.close()
    
    if not rows:
        return json.dumps({"error": f"未找到科目 '{subject}'", "grades": []}, ensure_ascii=False)
    
    return json.dumps({
        "subject": subject,
        "grades": [{"id": r["id"], "grade_key": r["grade_key"], "name": r["display_name"]} for r in rows]
    }, ensure_ascii=False)


@mcp.tool()
def search_questions(grade_subject_id: int, keyword: str = "", limit: int = 10) -> str:
    """搜索指定年级+科目的题目
    
    Args:
        grade_subject_id: 年级科目组合ID (通过 list_grades 获取)
        keyword: 搜索关键词（可选）
        limit: 返回题目数量上限（默认10）
    """
    conn = get_db()
    if keyword:
        rows = conn.execute("""
            SELECT id, question_text, question_type, options, answer, difficulty
            FROM questions 
            WHERE grade_subject_id = ? AND question_text LIKE ?
            ORDER BY RANDOM()
            LIMIT ?
        """, (grade_subject_id, f"%{keyword}%", limit)).fetchall()
    else:
        rows = conn.execute("""
            SELECT id, question_text, question_type, options, answer, difficulty
            FROM questions 
            WHERE grade_subject_id = ?
            ORDER BY RANDOM()
            LIMIT ?
        """, (grade_subject_id, limit)).fetchall()
    conn.close()
    
    questions = []
    for r in rows:
        q = {"id": r["id"], "text": r["question_text"], "type": r["question_type"], "difficulty": r["difficulty"]}
        if r["options"]:
            try:
                q["options"] = json.loads(r["options"])
            except:
                q["options"] = r["options"]
        questions.append(q)
    
    return json.dumps({"grade_subject_id": grade_subject_id, "total": len(questions), "questions": questions}, ensure_ascii=False)


@mcp.tool()
def get_answer(question_id: int) -> str:
    """获取指定题目的正确答案和解析
    
    Args:
        question_id: 题目ID
    """
    conn = get_db()
    row = conn.execute("SELECT id, question_text, answer, question_type FROM questions WHERE id = ?", (question_id,)).fetchone()
    conn.close()
    
    if not row:
        return json.dumps({"error": f"题目 #{question_id} 不存在"}, ensure_ascii=False)
    
    return json.dumps({
        "id": row["id"],
        "question": row["question_text"],
        "answer": row["answer"],
        "type": row["question_type"]
    }, ensure_ascii=False)


@mcp.tool()
def get_knowledge(grade_subject_id: int, limit: int = 20) -> str:
    """获取指定年级+科目的知识点
    
    Args:
        grade_subject_id: 年级科目组合ID
        limit: 返回知识点数量上限（默认20）
    """
    conn = get_db()
    rows = conn.execute("""
        SELECT id, title, content, category 
        FROM knowledge_points 
        WHERE grade_subject_id = ?
        LIMIT ?
    """, (grade_subject_id, limit)).fetchall()
    conn.close()
    
    points = [{"id": r["id"], "title": r["title"], "content": r["content"][:200] + "..." if len(r["content"] or "") > 200 else r["content"], "category": r["category"]} for r in rows]
    
    return json.dumps({"grade_subject_id": grade_subject_id, "total": len(points), "knowledge_points": points}, ensure_ascii=False)


@mcp.tool()
def ask_tutor(grade_subject_id: int, question: str) -> str:
    """向 AI 老师提问，获取学习辅导
    
    Args:
        grade_subject_id: 年级科目组合ID
        question: 学生的问题
    """
    if not DEEPSEEK_API_KEY:
        return json.dumps({"error": "未配置 DEEPSEEK_API_KEY，请在 .env 文件中设置"}, ensure_ascii=False)
    
    # Get grade and subject info
    conn = get_db()
    gs = conn.execute("""
        SELECT gs.id, g.display_name as grade_name, s.display_name as subject_name, s.name as subject_key
        FROM grade_subject gs
        JOIN grades g ON gs.grade_id = g.id
        JOIN subjects s ON gs.subject_id = s.id
        WHERE gs.id = ?
    """, (grade_subject_id,)).fetchone()
    
    # Get knowledge points for context
    knowledge = conn.execute("""
        SELECT title, content FROM knowledge_points 
        WHERE grade_subject_id = ? LIMIT 10
    """, (grade_subject_id,)).fetchall()
    conn.close()
    
    if not gs:
        return json.dumps({"error": f"无效的 grade_subject_id: {grade_subject_id}"}, ensure_ascii=False)
    
    # Build knowledge context
    knowledge_text = "\n".join([f"- {k['title']}: {k['content'][:150]}" for k in knowledge])
    
    # Build AI teacher prompt
    system_prompt = f"""你是一位耐心细致的{gs['grade_name']}{gs['subject_name']}老师。
你的教学风格是：
1. 用通俗易懂的语言解释知识点
2. 鼓励学生思考，不要直接给答案
3. 举贴近生活的例子帮助学生理解
4. 如果学生答错了，先肯定再纠正
5. 保持耐心和热情

当前教学参考知识点：
{knowledge_text}"""
    
    try:
        with httpx.Client(timeout=30) as client:
            resp = client.post(
                f"{DEEPSEEK_BASE_URL}/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": question}
                    ],
                    "temperature": 0.0,
                    "max_tokens": 1000
                }
            )
            result = resp.json()
            answer = result["choices"][0]["message"]["content"]
            
            return json.dumps({
                "grade": gs["grade_name"],
                "subject": gs["subject_name"],
                "question": question,
                "answer": answer
            }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"AI 老师回复失败: {str(e)}"}, ensure_ascii=False)


@mcp.tool()
def grade_student_answer(question_id: int, student_answer: str) -> str:
    """批改学生的答案并给出评分和评语
    
    Args:
        question_id: 题目ID
        student_answer: 学生的回答内容
    """
    if not DEEPSEEK_API_KEY:
        return json.dumps({"error": "未配置 DEEPSEEK_API_KEY"}, ensure_ascii=False)
    
    conn = get_db()
    row = conn.execute("""
        SELECT q.id, q.question_text, q.answer, q.question_type, q.difficulty,
               g.display_name as grade_name, s.display_name as subject_name
        FROM questions q
        JOIN grade_subject gs ON q.grade_subject_id = gs.id
        JOIN grades g ON gs.grade_id = g.id
        JOIN subjects s ON gs.subject_id = s.id
        WHERE q.id = ?
    """, (question_id,)).fetchone()
    conn.close()
    
    if not row:
        return json.dumps({"error": f"题目 #{question_id} 不存在"}, ensure_ascii=False)
    
    system_prompt = f"""你是一位{row['grade_name']}{row['subject_name']}老师，正在批改学生的答案。
题目：{row['question_text']}
标准答案：{row['answer']}
题型：{row['question_type']}
难度：{row['difficulty']}

请批改学生的回答，给出：
1. 分数（0-100）
2. 简短评语（鼓励为主）
3. 正确答案提示（如果答错了）"""
    
    try:
        with httpx.Client(timeout=30) as client:
            resp = client.post(
                f"{DEEPSEEK_BASE_URL}/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"学生的回答：{student_answer}"}
                    ],
                    "temperature": 0.0,
                    "max_tokens": 500
                }
            )
            result = resp.json()
            feedback = result["choices"][0]["message"]["content"]
            
            return json.dumps({
                "question_id": question_id,
                "question": row["question_text"],
                "correct_answer": row["answer"],
                "student_answer": student_answer,
                "feedback": feedback
            }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"批改失败: {str(e)}"}, ensure_ascii=False)


if __name__ == "__main__":
    mcp.run()
