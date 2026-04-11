"""Writing Agent - 撰写代理"""
from datetime import datetime
from tools.llm_client import create_dashscope_chat, call_llm


WRITING_SYSTEM_PROMPT = """你是一个专业的文章撰写助手。你的职责是：
1. 基于研究资料生成文章初稿
2. 根据审核反馈修改文章
3. 确保文章结构合理、内容完整"""

def create_writing_agent():
    chat = create_dashscope_chat(temperature=0.7, max_tokens=6000)

    def writing_agent(state: dict) -> dict:
        user_request = state.get("user_request", "")
        research_data = state.get("research_data")
        review_feedback = state.get("review_result", {}).get("feedback", "")
        iteration = state.get("iteration", 0)

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Writing",
            "action": "revise_draft" if review_feedback else "create_draft",
            "details": f"{'修改' if review_feedback else '生成'}文章 (迭代{iteration})"
        }

        if review_feedback:
            user_prompt = f"""用户请求：{user_request}
研究资料：{research_data.get('summary', '') if research_data else '无'}
审核反馈：{review_feedback}
请根据审核反馈修改文章。"""
        else:
            user_prompt = f"""用户请求：{user_request}
研究资料：{research_data.get('summary', '') if research_data else '无'}
请基于以上研究资料，撰写一篇完整的文章。"""

        try:
            draft = call_llm(chat, WRITING_SYSTEM_PROMPT, user_prompt)
        except Exception as e:
            draft = f"生成文章失败: {str(e)}"

        log_entry_end = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Writing",
            "action": "complete_draft",
            "details": "文章完成"
        }

        return {
            "draft": draft,
            "iteration": iteration + 1,
            "execution_log": state.get("execution_log", []) + [log_entry, log_entry_end]
        }

    return writing_agent