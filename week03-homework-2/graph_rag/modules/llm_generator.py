from typing import Dict, Any, Optional
from openai import OpenAI
from graph_rag.config import config
from graph_rag.utils.logger import get_logger

logger = get_logger(__name__)

class LLMGenerator:
    """LLM 生成模块 - 阿里百炼 (OpenAI 兼容接口)"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or config.llm.api_key
        self.client = None

    def initialize(self):
        """初始化 LLM"""
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=config.llm.base_url
        )
        logger.info("LLM 初始化完成")

    def generate(self, query: str, fusion_result: Dict[str, Any], reasoning_path: str) -> str:
        """
        生成最终回答

        Args:
            query: 用户原始问题
            fusion_result: 融合后的结果
            reasoning_path: 推理路径

        Returns:
            生成的回答文本
        """
        if self.client is None:
            self.initialize()

        # 构建提示词
        prompt = self._build_prompt(query, fusion_result, reasoning_path)

        try:
            response = self.client.chat.completions.create(
                model=config.llm.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的企业股权分析助手，负责解释股权结构和回答相关问题。"},
                    {"role": "user", "content": prompt}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"LLM 调用失败: {e}")
            return self._fallback_response(fusion_result, reasoning_path)

    def _build_prompt(self, query: str, fusion_result: Dict[str, Any], reasoning_path: str) -> str:
        """构建提示词"""
        kg_results = fusion_result.get('kg_results', [])

        prompt = f"""用户问题: {query}

请根据以下股权信息回答用户的问题。

【股权关系图谱查询结果】
{reasoning_path}

【详细信息】
"""

        for result in kg_results[:5]:
            prompt += f"- 股东: {result['shareholder_name']}, 持股比例: {result.get('final_percentage', 0):.2f}%\n"

        prompt += """
请用简洁清晰的语言回答用户的问题，并说明推理过程。
如果查询不到相关信息，请如实说明。
"""
        return prompt

    def _fallback_response(self, fusion_result: Dict[str, Any], reasoning_path: str) -> str:
        """LLM 调用失败时的备用响应"""
        kg_results = fusion_result.get('kg_results', [])

        if not kg_results:
            return "抱歉，未查询到相关的股权信息。"

        # 找到最大股东
        max_shareholder = max(kg_results, key=lambda x: x.get('final_percentage', 0))
        shareholder_name = max_shareholder['shareholder_name']
        percentage = max_shareholder.get('final_percentage', 0)

        return f"""根据股权图谱分析：

**回答**: {shareholder_name} 是该公司最大的股东，持股比例为 {percentage:.2f}%。

**推理路径**:
{reasoning_path}

（此为本地分析结果）"""