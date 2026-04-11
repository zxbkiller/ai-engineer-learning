"""Polishing Agent - 润色代理"""
from datetime import datetime
from tools.llm_client import create_dashscope_chat, call_llm
from tools.logger import logger


POLISHING_SYSTEM_PROMPT = """你是一个专业的文章润色专家。优化语言表达、统一风格、检查语法。"""

def create_polishing_agent():
    chat = create_dashscope_chat(temperature=0.5, max_tokens=6000)

    def polishing_agent(state: dict) -> dict:
        draft = state.get("draft", "")

        # 打印开始日志
        logger.print_agent_start("Polishing", {
            "draft": draft[:300] + "..." if draft and len(draft) > 300 else draft,
            "draft_length": len(draft) if draft else 0
        })

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Polishing",
            "action": "start_polishing",
            "details": "开始润色"
        }

        user_prompt = f"请润色以下文章：\n{draft}"

        try:
            final_article = call_llm(chat, POLISHING_SYSTEM_PROMPT, user_prompt)
        except Exception as e:
            final_article = f"润色失败: {str(e)}"

        # 打印完成日志
        logger.print_agent_end("Polishing", {
            "final_article": final_article[:300] + "..." if final_article and len(final_article) > 300 else final_article,
            "final_article_length": len(final_article) if final_article else 0
        })

        log_entry_end = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Polishing",
            "action": "complete_polishing",
            "details": "润色完成"
        }

        return {
            "final_article": final_article,
            "execution_log": state.get("execution_log", []) + [log_entry, log_entry_end]
        }

    return polishing_agent