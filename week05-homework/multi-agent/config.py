import os
from dotenv import load_dotenv

load_dotenv()

# 百炼（DashScope）配置
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")
if not DASHSCOPE_API_KEY:
    raise ValueError("DASHSCOPE_API_KEY environment variable is required")

# Brave Search MCP配置（可选，需要MCP Server）
BRAVE_SEARCH_API_KEY = os.getenv("BRAVE_SEARCH_API_KEY", "")

# 工作流配置
MAX_REVIEW_ITERATIONS = 3  # 最大审核循环次数
MAX_RETRY_COUNT = 2       # 最大重试次数