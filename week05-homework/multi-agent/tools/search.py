"""搜索工具封装"""
from typing import List, Dict
from langchain_community.tools import TavilySearchResults


def create_search_tool(max_results: int = 5) -> TavilySearchResults:
    """
    创建搜索工具（使用Tavily作为Brave Search的替代）

    Args:
        max_results: 最大返回结果数

    Returns:
        搜索工具实例
    """
    return TavilySearchResults(max_results=max_results)


def search_topic(query: str, max_results: int = 5) -> str:
    """
    搜索主题并返回格式化结果

    Args:
        query: 搜索查询
        max_results: 最大结果数

    Returns:
        格式化的搜索结果
    """
    tool = create_search_tool(max_results)
    results = tool.invoke(query)

    if not results:
        return f"未找到关于'{query}'的相关信息"

    formatted = []
    for i, r in enumerate(results, 1):
        title = r.get("title", "无标题")
        content = r.get("content", "无内容")
        url = r.get("url", "")
        formatted.append(f"### {i}. {title}\n{content}\n来源: {url}\n")

    return "\n".join(formatted)