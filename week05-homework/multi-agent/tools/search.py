"""搜索工具封装"""
from typing import List, Dict
from langchain_tavily import TavilySearch


def create_search_tool(max_results: int = 5) -> TavilySearch:
    """
    创建搜索工具（使用Tavily作为Brave Search的替代）

    Args:
        max_results: 最大返回结果数

    Returns:
        搜索工具实例
    """
    if not isinstance(max_results, int) or max_results < 1 or max_results > 10:
        raise ValueError("max_results必须在1-10之间")
    return TavilySearch(max_results=max_results)


def search_topic(query: str, max_results: int = 5) -> str:
    """
    搜索主题并返回格式化结果

    Args:
        query: 搜索查询
        max_results: 最大结果数

    Returns:
        格式化的搜索结果
    """
    # 输入验证
    if not query or not isinstance(query, str) or not query.strip():
        raise ValueError("query不能为空")

    if not isinstance(max_results, int) or max_results < 1 or max_results > 10:
        raise ValueError("max_results必须在1-10之间")

    try:
        tool = create_search_tool(max_results)
        results = tool.invoke(query)
    except Exception as e:
        return f"搜索出错: {str(e)}"

    # 处理字典格式的响应（Tavily返回格式）
    if isinstance(results, dict):
        results = results.get("results", [])

    if not results:
        return f"未找到关于'{query}'的相关信息"

    formatted = []
    for i, r in enumerate(results, 1):
        if not isinstance(r, dict):
            continue
        title = r.get("title") or "无标题"
        content = r.get("content") or "无内容"
        url = r.get("url") or ""
        formatted.append(f"### {i}. {title}\n{content}\n来源: {url}\n")

    if not formatted:
        return f"未找到关于'{query}'的相关信息"

    return "\n".join(formatted)