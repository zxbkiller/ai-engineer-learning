"""Research Agent - 研究代理"""
from datetime import datetime
from langchain_core.tools import tool
from tools.llm_client import create_dashscope_chat, call_llm
from tools.search import search_topic
from tools.logger import logger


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

        # 打印开始日志
        logger.print_agent_start("Research", {
            "user_request": user_request
        })

        # 输入验证
        if not user_request or not user_request.strip():
            logger.print_progress("Research Agent 输入验证失败", "ERROR")
            return {
                "research_data": {"topics": [], "findings": [], "error": "user_request不能为空"},
                "execution_log": state.get("execution_log", [])
            }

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

        try:
            topics_response = call_llm(
                chat,
                "你是一个助手，负责提取搜索关键词。",
                search_topics_prompt
            )
        except Exception as e:
            return {
                "research_data": {"topics": [], "findings": [], "error": f"调用LLM失败: {str(e)}"},
                "execution_log": state.get("execution_log", []) + [log_entry]
            }

        # 处理空响应
        if not topics_response or not topics_response.strip():
            return {
                "research_data": {"topics": [], "findings": [], "error": "未获取到搜索主题"},
                "execution_log": state.get("execution_log", []) + [log_entry]
            }

        # 对每个主题进行搜索
        research_data = {"topics": [], "findings": []}
        topics = [t.strip() for t in topics_response.split(",") if t.strip()]

        print(f"\n{'─' * 60}")
        print(f"【开始搜索 {len(topics)} 个主题】")
        print(f"{'─' * 60}")

        for topic in topics:
            print(f"\n▶ 搜索主题: {topic}")
            try:
                search_result = search_topic(topic)
            except Exception as e:
                search_result = f"搜索失败: {str(e)}"
                logger.print_progress(f"搜索'{topic}'失败: {str(e)}", "ERROR")

            research_data["topics"].append(topic)
            research_data["findings"].append({
                "topic": topic,
                "content": search_result
            })

            # 输出搜索结果详情
            print(f"  └─ 结果长度: {len(search_result) if search_result else 0} 字符")
            print(f"  └─ 结果内容:")
            for line in (search_result or "无结果").split('\n'):
                print(f"     {line}")

        print(f"\n{'─' * 60}")
        print(f"【搜索完成，开始生成摘要】")
        print(f"{'─' * 60}")

        # 使用LLM整合研究结果
        summary_prompt = f"""请根据以下研究资料，生成一份结构化的研究摘要：

{chr(10).join([f"主题: {f['topic']}\n内容: {f['content']}" for f in research_data['findings']])}

请生成：
1. 核心发现（3-5点）
2. 关键数据和引用
3. 文章结构建议"""

        try:
            summary = call_llm(
                chat,
                RESEARCH_SYSTEM_PROMPT,
                summary_prompt
            )
        except Exception as e:
            summary = f"生成摘要失败: {str(e)}"

        research_data["summary"] = summary

        # 输出完整摘要信息
        print(f"\n{'─' * 60}")
        print(f"【生成的研究摘要 - 共 {len(summary) if summary else 0} 字符】")
        print(f"{'─' * 60}")
        if summary:
            for line in summary.split('\n'):
                print(f"  {line}")
        else:
            print("  (无摘要)")

        # 添加完成日志
        logger.print_agent_end("Research", {
            "research_data": {
                "topics": research_data.get("topics", []),
                "findings_count": len(research_data.get("findings", [])),
                "summary_length": len(summary) if summary else 0
            }
        })

        log_entry_end = {
            "timestamp": datetime.now().isoformat(),
            "agent": "Research",
            "action": "complete_research",
            "details": f"研究完成，发现 {len(research_data.get('findings', []))} 个主题"
        }

        return {
            "research_data": research_data,
            "execution_log": state.get("execution_log", []) + [log_entry, log_entry_end]
        }

    return research_agent