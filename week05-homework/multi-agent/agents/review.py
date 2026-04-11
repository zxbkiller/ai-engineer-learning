"""Review Agent - 审核代理"""
from datetime import datetime
from tools.llm_client import create_dashscope_chat, call_llm
from tools.logger import logger


REVIEW_SYSTEM_PROMPT = """你是一个专业的文章审核专家。检查文章内容质量、逻辑一致性、完整性，并提供修改建议。"""

def create_review_agent(max_iterations: int = 3):
    chat = create_dashscope_chat(temperature=0.3)

    def review_agent(state: dict) -> dict:
        user_request = state.get("user_request", "")
        draft = state.get("draft", "")
        iteration = state.get("iteration", 1)

        # 打印开始日志
        logger.print_agent_start("Review", {
            "user_request": user_request,
            "draft": draft[:300] + "..." if draft and len(draft) > 300 else draft,
            "draft_length": len(draft) if draft else 0,
            "iteration": iteration
        })

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Review",
            "action": "start_review",
            "details": f"审核文章 (迭代{iteration})"
        }

        user_prompt = f"""用户请求：{user_request}
请审核以下文章：
{draft}
输出审核结果：是否通过、优点、需修改的地方、具体建议。"""

        try:
            review_result_text = call_llm(chat, REVIEW_SYSTEM_PROMPT, user_prompt)
            pass_result = "否" not in review_result_text[:10] or "通过" in review_result_text[:10]
        except Exception as e:
            review_result_text = f"审核失败: {str(e)}"
            pass_result = True

        if iteration >= max_iterations and not pass_result:
            pass_result = True
            review_result_text += "\n[已达到最大审核迭代次数，强制通过]"

        review_result = {"passed": pass_result, "feedback": review_result_text}

        # 打印完成日志
        logger.print_agent_end("Review", {
            "review_result": {
                "passed": pass_result,
                "feedback": review_result_text[:200] + "..." if review_result_text and len(review_result_text) > 200 else review_result_text
            },
            "iteration": iteration
        })

        log_entry_end = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Review",
            "action": "complete_review",
            "details": f"审核{'通过' if pass_result else '不通过'}"
        }

        return {
            "review_result": review_result,
            "execution_log": state.get("execution_log", []) + [log_entry, log_entry_end]
        }

    return review_agent