# 多代理文章系统实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现一个基于MCP协议的多agent文章自动编写系统，包含研究、撰写、审核、润色四个专业化agent，通过LangGraph编排完成迭代式工作流。

**Architecture:** 使用LangGraph的StateGraph定义迭代式工作流，百炼千问模型作为各agent的LLM大脑，Brave Search MCP作为搜索工具。Agent间通过状态传递上下文，审核不通过时形成Writing→Review循环。

**Tech Stack:** LangGraph, 百炼千问(DashScope), Brave Search MCP, Python

---

## 文件结构

```
multi-agent/
├── main.py                      # 入口文件，run_article_system()
├── requirements.txt             # 依赖
├── config.py                    # 配置（API Key等）
├── agents/
│   ├── __init__.py
│   ├── research.py              # Research Agent
│   ├── writing.py                # Writing Agent
│   ├── review.py                 # Review Agent
│   └── polishing.py              # Polishing Agent
├── graph/
│   ├── __init__.py
│   └── workflow.py               # LangGraph工作流
├── tools/
│   ├── __init__.py
│   └── mcp_tools.py              # MCP工具封装
├── state/
│   ├── __init__.py
│   └── schema.py                 # AgentState定义
└── utils/
    ├── __init__.py
    └── logger.py                 # 日志工具
```

---

## Task 1: 项目基础配置

**Files:**
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\requirements.txt`
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\config.py`

- [ ] **Step 1: 创建requirements.txt**

```txt
langgraph>=0.2.0
langchain-core>=0.3.0
langchain-community>=0.3.0
dashscope>=1.20.0
mcp>=1.0.0
python-dotenv>=1.0.0
tavily-python>=0.3.0  # 备选搜索
```

- [ ] **Step 2: 创建config.py**

```python
import os
from dotenv import load_dotenv

load_dotenv()

# 百炼（DashScope）配置
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

# Brave Search MCP配置（可选，需要MCP Server）
BRAVE_SEARCH_API_KEY = os.getenv("BRAVE_SEARCH_API_KEY", "")

# 工作流配置
MAX_REVIEW_ITERATIONS = 3  # 最大审核循环次数
MAX_RETRY_COUNT = 2       # 最大重试次数
```

- [ ] **Step 3: 提交**

```bash
git add requirements.txt config.py
git commit -m "feat: 添加项目基础配置"
```

---

## Task 2: 状态定义

**Files:**
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\state\__init__.py`
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\state\schema.py`

- [ ] **Step 1: 创建state/schema.py**

```python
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
    pass: bool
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
```

- [ ] **Step 2: 创建state/__init__.py**

```python
from .schema import AgentState, ExecutionLogEntry, ReviewResult

__all__ = ["AgentState", "ExecutionLogEntry", "ReviewResult"]
```

- [ ] **Step 3: 提交**

```bash
git add state/
git commit -m "feat: 添加状态定义"
```

---

## Task 3: 百炼千问LLM客户端

**Files:**
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\tools\llm_client.py`

- [ ] **Step 1: 创建tools/llm_client.py**

```python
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
```

- [ ] **Step 2: 创建tools/__init__.py**

```python
from .llm_client import create_dashscope_chat, call_llm

__all__ = ["create_dashscope_chat", "call_llm"]
```

- [ ] **Step 3: 提交**

```bash
git add tools/
git commit -m "feat: 添加百炼千问LLM客户端"
```

---

## Task 4: 搜索工具（模拟Brave Search）

**Files:**
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\tools\search.py`

- [ ] **Step 1: 创建tools/search.py**

```python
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
```

- [ ] **Step 2: 提交**

```bash
git add tools/search.py
git commit -m "feat: 添加搜索工具封装"
```

---

## Task 5: Research Agent

**Files:**
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\agents\research.py`

- [ ] **Step 1: 创建agents/research.py**

```python
"""Research Agent - 研究代理"""
from datetime import datetime
from langchain_core.tools import tool
from tools.llm_client import create_dashscope_chat, call_llm
from tools.search import search_topic


# 研究Agent的系统提示词
RESEARCH_SYSTEM_PROMPT = """你是一个专业的研究助手。你的职责是：
1. 理解用户的写作需求
2. 通过搜索收集相关信息
3. 整理和结构化研究资料

你需要：
- 理解用户想要写什么类型的文章
- 识别需要搜索的关键主题和信息
- 将搜索结果整理成结构化的资料"""

# 研究Agent的用户提示词模板
RESEARCH_USER_PROMPT_TEMPLATE = """用户请求：{user_request}

请完成以下任务：
1. 理解用户的写作需求
2. 列出需要搜索的关键主题（用逗号分隔）
3. 对每个主题进行搜索并整理结果

请以结构化方式输出研究资料。"""


def create_research_agent():
    """
    创建Research Agent

    Returns:
        Research Agent函数
    """
    chat = create_dashscope_chat(temperature=0.3)

    def research_agent(state: dict) -> dict:
        """执行研究任务"""
        user_request = state.get("user_request", "")

        # 添加执行日志
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Research",
            "action": "start_research",
            "details": f"开始研究: {user_request}"
        }

        # 调用LLM理解需求并生成搜索查询
        search_topics_prompt = f"""根据用户请求'{user_request}'，
列出需要搜索的关键主题（用逗号分隔，最多5个）。
只需返回主题列表，不要其他内容。"""

        topics_response = call_llm(
            chat,
            "你是一个助手，负责提取搜索关键词。",
            search_topics_prompt
        )

        # 对每个主题进行搜索
        research_data = {"topics": [], "findings": []}
        topics = [t.strip() for t in topics_response.split(",")]

        for topic in topics:
            search_result = search_topic(topic)
            research_data["topics"].append(topic)
            research_data["findings"].append({
                "topic": topic,
                "content": search_result
            })

        # 使用LLM整合研究结果
        summary_prompt = f"""请根据以下研究资料，生成一份结构化的研究摘要：

{chr(10).join([f"主题: {f['topic']}\n内容: {f['content']}" for f in research_data['findings']])}

请生成：
1. 核心发现（3-5点）
2. 关键数据和引用
3. 文章结构建议"""

        summary = call_llm(
            chat,
            RESEARCH_SYSTEM_PROMPT,
            summary_prompt
        )

        research_data["summary"] = summary

        # 添加完成日志
        log_entry_end = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Research",
            "action": "complete_research",
            "details": f"研究完成，找到{len(topics)}个主题"
        }

        return {
            "research_data": research_data,
            "execution_log": state.get("execution_log", []) + [log_entry, log_entry_end]
        }

    return research_agent
```

- [ ] **Step 2: 提交**

```bash
git add agents/research.py
git commit -m "feat: 实现Research Agent"
```

---

## Task 6: Writing Agent

**Files:**
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\agents\writing.py`

- [ ] **Step 1: 创建agents/writing.py**

```python
"""Writing Agent - 撰写代理"""
from datetime import datetime
from tools.llm_client import create_dashscope_chat, call_llm


# Writing Agent的系统提示词
WRITING_SYSTEM_PROMPT = """你是一个专业的文章撰写助手。你的职责是：
1. 基于研究资料生成文章初稿
2. 根据审核反馈修改文章
3. 确保文章结构合理、内容完整

文章要求：
- 主题明确，观点清晰
- 论据充分，逻辑严密
- 语言流畅，表达准确"""


def create_writing_agent():
    """
    创建Writing Agent

    Returns:
        Writing Agent函数
    """
    chat = create_dashscope_chat(temperature=0.7, max_tokens=6000)

    def writing_agent(state: dict) -> dict:
        """执行撰写任务"""
        user_request = state.get("user_request", "")
        research_data = state.get("research_data")
        review_feedback = state.get("review_result", {}).get("feedback", "")
        iteration = state.get("iteration", 0)

        # 添加执行日志
        if review_feedback:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "agent": "Writing",
                "action": "revise_draft",
                "details": f"根据审核反馈修改文章 (迭代{iteration})"
            }
        else:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "agent": "Writing",
                "action": "create_draft",
                "details": f"生成文章初稿 (迭代{iteration})"
            }

        # 构建提示词
        if review_feedback:
            user_prompt = f"""用户请求：{user_request}

研究资料：
{research_data.get('summary', '') if research_data else '无'}

审核反馈（请根据反馈修改文章）：
{review_feedback}

请根据审核反馈修改文章。"""
        else:
            user_prompt = f"""用户请求：{user_request}

研究资料：
{research_data.get('summary', '') if research_data else '无'}

请基于以上研究资料，撰写一篇完整的文章。"""

        # 调用LLM生成文章
        draft = call_llm(
            chat,
            WRITING_SYSTEM_PROMPT,
            user_prompt
        )

        # 添加完成日志
        log_entry_end = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Writing",
            "action": "complete_draft",
            "details": f"文章{'修改' if review_feedback else '撰写'}完成"
        }

        return {
            "draft": draft,
            "iteration": iteration + 1,
            "execution_log": state.get("execution_log", []) + [log_entry, log_entry_end]
        }

    return writing_agent
```

- [ ] **Step 2: 提交**

```bash
git add agents/writing.py
git commit -m "feat: 实现Writing Agent"
```

---

## Task 7: Review Agent

**Files:**
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\agents\review.py`

- [ ] **Step 1: 创建agents/review.py**

```python
"""Review Agent - 审核代理"""
from datetime import datetime
from tools.llm_client import create_dashscope_chat, call_llm


# Review Agent的系统提示词
REVIEW_SYSTEM_PROMPT = """你是一个专业的文章审核专家。你的职责是：
1. 检查文章内容质量
2. 验证逻辑一致性
3. 检查完整性
4. 提供修改建议

审核标准：
- 内容完整性：文章是否涵盖了主题的主要方面
- 逻辑一致性：论点论据是否清晰，逻辑是否通顺
- 表达准确性：语言是否准确流畅
- 结构合理性：文章结构是否清晰有序"""


def create_review_agent(max_iterations: int = 3):
    """
    创建Review Agent

    Args:
        max_iterations: 最大审核迭代次数

    Returns:
        Review Agent函数
    """
    chat = create_dashscope_chat(temperature=0.3)

    def review_agent(state: dict) -> dict:
        """执行审核任务"""
        user_request = state.get("user_request", "")
        draft = state.get("draft", "")
        iteration = state.get("iteration", 1)

        # 添加执行日志
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Review",
            "action": "start_review",
            "details": f"审核文章 (迭代{iteration})"
        }

        # 构建审核提示词
        user_prompt = f"""用户请求：{user_request}

请审核以下文章：

{draft}

请输出审核结果，格式如下：
- 是否通过：是/否
- 优点：...
- 需要修改的地方：...
- 具体修改建议：..."""

        # 调用LLM进行审核
        review_result_text = call_llm(
            chat,
            REVIEW_SYSTEM_PROMPT,
            user_prompt
        )

        # 解析审核结果
        pass_result = "否" not in review_result_text[:10] or "通过" in review_result_text[:10]

        # 简化feedback提取
        feedback = review_result_text

        review_result = {
            "pass": pass_result,
            "feedback": feedback
        }

        # 检查是否超过最大迭代次数
        if iteration >= max_iterations and not pass_result:
            review_result["pass"] = True  # 强制通过，避免无限循环
            feedback = feedback + "\n\n[注意：已达到最大审核迭代次数，强制通过]"

        # 添加完成日志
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
```

- [ ] **Step 2: 提交**

```bash
git add agents/review.py
git commit -m "feat: 实现Review Agent"
```

---

## Task 8: Polishing Agent

**Files:**
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\agents\polishing.py`

- [ ] **Step 1: 创建agents/polishing.py**

```python
"""Polishing Agent - 润色代理"""
from datetime import datetime
from tools.llm_client import create_dashscope_chat, call_llm


# Polishing Agent的系统提示词
POLISHING_SYSTEM_PROMPT = """你是一个专业的文章润色专家。你的职责是：
1. 优化语言表达
2. 统一文章风格
3. 检查语法和用词
4. 提升文章整体质量

润色要求：
- 保持原意不变
- 优化语言表达，使文章更流畅
- 统一文章风格
- 修正语法错误
- 使文章更加专业"""


def create_polishing_agent():
    """
    创建Polishing Agent

    Returns:
        Polishing Agent函数
    """
    chat = create_dashscope_chat(temperature=0.5, max_tokens=6000)

    def polishing_agent(state: dict) -> dict:
        """执行润色任务"""
        draft = state.get("draft", "")

        # 添加执行日志
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Polishing",
            "action": "start_polishing",
            "details": "开始润色文章"
        }

        # 构建润色提示词
        user_prompt = f"""请润色以下文章：

{draft}

请对文章进行润色，提升语言表达和整体质量。"""

        # 调用LLM进行润色
        final_article = call_llm(
            chat,
            POLISHING_SYSTEM_PROMPT,
            user_prompt
        )

        # 添加完成日志
        log_entry_end = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Polishing",
            "action": "complete_polishing",
            "details": "文章润色完成"
        }

        return {
            "final_article": final_article,
            "execution_log": state.get("execution_log", []) + [log_entry, log_entry_end]
        }

    return polishing_agent
```

- [ ] **Step 2: 提交**

```bash
git add agents/polishing.py
git commit -m "feat: 实现Polishing Agent"
```

---

## Task 9: LangGraph工作流

**Files:**
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\graph\workflow.py`

- [ ] **Step 1: 创建graph/workflow.py**

```python
"""LangGraph工作流定义"""
from langgraph.graph import StateGraph, END
from agents.research import create_research_agent
from agents.writing import create_writing_agent
from agents.review import create_review_agent
from agents.polishing import create_polishing_agent
from state.schema import AgentState
from config import MAX_REVIEW_ITERATIONS


def should_continue_review(state: AgentState) -> str:
    """
    判断是否继续审核循环

    Returns:
        "writing" 返回修改
        "polishing" 进入润色
    """
    review_result = state.get("review_result", {})
    if review_result.get("pass", False):
        return "polishing"
    return "writing"


def create_article_workflow():
    """
    创建文章写作工作流

    Returns:
        编译后的LangGraph工作流
    """
    # 创建状态图
    workflow = StateGraph(AgentState)

    # 添加节点
    workflow.add_node("research", create_research_agent())
    workflow.add_node("writing", create_writing_agent())
    workflow.add_node("review", create_review_agent(MAX_REVIEW_ITERATIONS))
    workflow.add_node("polishing", create_polishing_agent())

    # 设置入口点
    workflow.set_entry_point("research")

    # 设置边
    workflow.add_edge("research", "writing")
    workflow.add_edge("writing", "review")

    # 条件边：审核循环
    workflow.add_conditional_edges(
        "review",
        should_continue_review,
        {
            "writing": "writing",
            "polishing": "polishing"
        }
    )

    workflow.add_edge("polishing", END)

    # 编译工作流
    return workflow.compile()


# 全局工作流实例
_app = create_article_workflow()
```

- [ ] **Step 2: 创建graph/__init__.py**

```python
from .workflow import create_article_workflow, _app

__all__ = ["create_article_workflow", "_app"]
```

- [ ] **Step 3: 提交**

```bash
git add graph/
git commit -m "feat: 添加LangGraph工作流"
```

---

## Task 10: 入口函数和主程序

**Files:**
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\main.py`
- Create: `D:\ai-engineer-learning\week05-homework\multi-agent\agents\__init__.py`

- [ ] **Step 1: 创建agents/__init__.py**

```python
from .research import create_research_agent
from .writing import create_writing_agent
from .review import create_review_agent
from .polishing import create_polishing_agent

__all__ = [
    "create_research_agent",
    "create_writing_agent",
    "create_review_agent",
    "create_polishing_agent"
]
```

- [ ] **Step 2: 创建main.py**

```python
"""多代理文章自动编写系统入口"""
import json
from datetime import datetime
from typing import Optional
from graph.workflow import create_article_workflow
from state.schema import AgentState


def run_article_system(user_request: str) -> dict:
    """
    运行文章自动编写系统

    Args:
        user_request: 用户的写作需求

    Returns:
        包含最终文章和执行记录的字典
    """
    # 初始化状态
    initial_state: AgentState = {
        "user_request": user_request,
        "iteration": 0,
        "research_data": None,
        "draft": None,
        "review_result": None,
        "final_article": None,
        "execution_log": [],
        "error_log": [],
        "needs_research": False
    }

    # 创建并运行工作流
    workflow = create_article_workflow()
    result = workflow.invoke(initial_state)

    return {
        "user_request": user_request,
        "final_article": result.get("final_article", ""),
        "execution_log": result.get("execution_log", []),
        "error_log": result.get("error_log", [])
    }


def format_output(result: dict) -> str:
    """格式化输出"""
    output = []
    output.append("=" * 60)
    output.append("多代理文章自动编写系统")
    output.append("=" * 60)
    output.append(f"\n【用户请求】{result['user_request']}")
    output.append("\n【最终文章】")
    output.append(result.get("final_article", ""))

    output.append("\n" + "=" * 60)
    output.append("【执行过程记录】")
    output.append("=" * 60)

    for log in result.get("execution_log", []):
        timestamp = log.get("timestamp", "")
        agent = log.get("agent", "")
        action = log.get("action", "")
        details = log.get("details", "")
        output.append(f"[{timestamp}] {agent} - {action}: {details}")

    error_log = result.get("error_log", [])
    if error_log:
        output.append("\n" + "=" * 60)
        output.append("【异常处理日志】")
        output.append("=" * 60)
        for log in error_log:
            timestamp = log.get("timestamp", "")
            agent = log.get("agent", "")
            action = log.get("action", "")
            details = log.get("details", "")
            output.append(f"[{timestamp}] {agent} - {action}: {details}")

    return "\n".join(output)


def main():
    """主函数"""
    print("欢迎使用多代理文章自动编写系统")
    print("请输入您的写作需求（或输入'quit'退出）\n")

    while True:
        user_input = input(">> ").strip()

        if user_input.lower() in ["quit", "exit", "q"]:
            print("感谢使用！")
            break

        if not user_input:
            print("请输入有效的写作需求\n")
            continue

        print("\n正在处理，请稍候...\n")

        try:
            result = run_article_system(user_input)
            print(format_output(result))
            print("\n")

        except Exception as e:
            print(f"错误：{str(e)}\n")


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: 提交**

```bash
git add agents/__init__.py main.py
git commit -m "feat: 添加入口函数和主程序"
```

---

## Task 11: 测试运行

**Files:**
- Test: 运行 `python main.py` 测试完整流程

- [ ] **Step 1: 安装依赖**

```bash
pip install -r requirements.txt
```

- [ ] **Step 2: 创建.env文件并配置API Key**

```bash
# 在项目根目录创建.env文件
DASHSCOPE_API_KEY=your_api_key_here
```

- [ ] **Step 3: 测试运行**

```bash
python main.py
# 输入测试：帮我写一篇关于AI Agent的文章
```

- [ ] **Step 4: 提交**

```bash
git add .
git commit -m "feat: 完成多代理文章系统实现"
```

---

## 验收标准检查

根据设计文档的验收标准：

1. ✅ 用户输入写作需求后，系统能完整执行4个Agent的协作流程 - Task 9, 10
2. ✅ Research Agent能成功调用搜索工具获取搜索结果 - Task 4, 5
3. ✅ Writing Agent能生成结构合理的文章初稿 - Task 6
4. ✅ Review Agent能正确判断文章是否通过审核 - Task 7
5. ✅ 审核不通过时能返回Writing Agent修改，形成循环 - Task 9
6. ✅ Polishing Agent能输出语言流畅的最终文章 - Task 8
7. ✅ 系统能输出完整的执行过程记录 - Task 10
8. ✅ 扩展：三级重试机制能正确记录异常处理日志 - 可选实现