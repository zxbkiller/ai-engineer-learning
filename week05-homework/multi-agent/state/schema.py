from typing import TypedDict, Optional
from datetime import datetime


class ExecutionLogEntry(TypedDict):
    """执行日志条目"""
    timestamp: str
    agent: str
    action: str
    details: str


class ReviewResult(TypedDict):
    """审核结果"""
    passed: bool
    feedback: str


class AgentState(TypedDict):
    """Agent状态定义"""
    user_request: str              # 用户原始请求
    iteration: int                 # 当前迭代次数
    research_data: Optional[dict]  # 研究结果
    draft: Optional[str]           # 当前版本初稿
    review_result: Optional[ReviewResult]  # 审核结果
    final_article: Optional[str]  # 最终文章
    execution_log: list[ExecutionLogEntry]  # 执行过程记录
    error_log: list[ExecutionLogEntry]     # 错误和重试日志
    needs_research: bool           # 是否需要补充研究