"""百炼千问（DashScope）LLM客户端"""
import os
from typing import Optional
from langchain_community.chat_models import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from config import DASHSCOPE_API_KEY


class LLMCallError(Exception):
    """LLM调用异常"""
    pass


def create_dashscope_chat(
    model: str = "qwen-max",
    temperature: float = 0.7,
    max_tokens: int = 4000
) -> ChatOpenAI:
    """
    创建百炼千问聊天模型实例

    Args:
        model: 模型名称，默认qwen-max
        temperature: 温度参数，范围0-2
        max_tokens: 最大token数

    Raises:
        ValueError: temperature超出有效范围
    """
    if not isinstance(temperature, (int, float)):
        raise ValueError("temperature必须是数字类型")
    if temperature < 0 or temperature > 2:
        raise ValueError("temperature必须在0-2范围内")

    if not isinstance(max_tokens, int) or max_tokens <= 0:
        raise ValueError("max_tokens必须是正整数")
    if not isinstance(model, str) or not model.strip():
        raise ValueError("model不能为空")

    return ChatOpenAI(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=DASHSCOPE_API_KEY,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
    )


def call_llm(
    chat: ChatOpenAI,
    system_prompt: str,
    user_prompt: str
) -> str:
    """
    调用LLM生成回复

    Args:
        chat: ChatOpenAI实例
        system_prompt: 系统提示词
        user_prompt: 用户提示词

    Returns:
        LLM生成的回复文本

    Raises:
        LLMCallError: 调用LLM失败或参数无效
    """
    # 参数验证
    if system_prompt is None or (isinstance(system_prompt, str) and not system_prompt.strip()):
        raise LLMCallError("system_prompt不能为空")
    if user_prompt is None or (isinstance(user_prompt, str) and not user_prompt.strip()):
        raise LLMCallError("user_prompt不能为空")

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ]
    try:
        response = chat.invoke(messages)
        return response.content
    except Exception as e:
        raise LLMCallError(f"LLM调用失败: {str(e)}") from e