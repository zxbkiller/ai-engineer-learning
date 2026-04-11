"""百炼千问（DashScope）LLM客户端"""
import os
from typing import Optional
from langchain_community.chat_models import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from config import DASHSCOPE_API_KEY


def create_dashscope_chat(
    model: str = "qwen-max",
    temperature: float = 0.7,
    max_tokens: int = 4000
) -> ChatOpenAI:
    """
    创建百炼千问聊天模型实例

    Args:
        model: 模型名称，默认qwen-max
        temperature: 温度参数
        max_tokens: 最大token数
    """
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
    """
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ]
    response = chat.invoke(messages)
    return response.content