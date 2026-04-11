from typing import Dict, Any, Optional, List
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

    def generate(self, query: str, fusion_result: Dict[str, Any], reasoning_path: str, company_info: Dict = None, subsidiaries: List[Dict] = None) -> str:
        """
        生成最终回答

        Args:
            query: 用户原始问题
            fusion_result: 融合后的结果
            reasoning_path: 推理路径
            company_info: 公司基本信息
            subsidiaries: 子公司列表

        Returns:
            生成的回答文本
        """
        if self.client is None:
            self.initialize()

        if subsidiaries is None:
            subsidiaries = []

        # 构建提示词
        prompt = self._build_prompt(query, fusion_result, reasoning_path, company_info, subsidiaries)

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
            return self._fallback_response(fusion_result, reasoning_path, company_info, subsidiaries)

    def _build_prompt(self, query: str, fusion_result: Dict[str, Any], reasoning_path: str, company_info: Dict = None, subsidiaries: List[Dict] = None) -> str:
        """构建提示词"""
        kg_results = fusion_result.get('kg_results', [])
        if subsidiaries is None:
            subsidiaries = []

        prompt = f"""用户问题: {query}

请根据以下股权信息回答用户的问题。

【公司基本信息】
"""
        if company_info:
            prompt += f"- 公司名称: {company_info.get('name', '未知')}\n"
            prompt += f"- 行业: {company_info.get('industry', '未知')}\n"
            prompt += f"- 统一社会信用代码: {company_info.get('registration_number', '未知')}\n"
            prompt += f"- 企业简介: {company_info.get('description', '暂无')}\n"
        else:
            prompt += "暂无基本信息\n"

        prompt += """
【股东关系图谱查询结果】
"""
        prompt += f"{reasoning_path}\n"

        prompt += """
【详细股东信息】
"""
        if kg_results:
            for result in kg_results[:5]:
                prompt += f"- 股东: {result['shareholder_name']}, 持股比例: {result.get('final_percentage', 0):.2f}%\n"
        else:
            prompt += "无股东信息\n"

        prompt += """
【子公司/控股公司信息】
"""
        if subsidiaries:
            for sub in subsidiaries[:5]:
                prompt += f"- 子公司: {sub['subsidiary_name']}, 持股比例: {sub.get('final_percentage', 0):.2f}%\n"
        else:
            prompt += "无子公司信息\n"

        prompt += """
请用简洁清晰的语言回答用户的问题，并说明推理过程。
如果查询不到相关信息，请如实说明。
"""
        return prompt

    def _fallback_response(self, fusion_result: Dict[str, Any], reasoning_path: str, company_info: Dict = None, subsidiaries: List[Dict] = None) -> str:
        """LLM 调用失败时的备用响应"""
        kg_results = fusion_result.get('kg_results', [])
        if subsidiaries is None:
            subsidiaries = []

        # 如果公司信息和子公司信息都没有，返回无信息提示
        if not kg_results and not subsidiaries and not company_info:
            return "抱歉，未查询到相关的股权信息。"

        response_parts = []

        # 添加公司基本信息
        if company_info:
            response_parts.append(f"**公司名称**: {company_info.get('name', '未知')}")
            response_parts.append(f"**行业**: {company_info.get('industry', '未知')}")
            response_parts.append(f"**企业简介**: {company_info.get('description', '暂无')}")

        # 添加子公司信息
        if subsidiaries:
            response_parts.append("\n**子公司/控股公司**:")
            for sub in subsidiaries[:5]:
                pct = sub.get('final_percentage', 0)
                response_parts.append(f"- {sub['subsidiary_name']}: 持股 {pct:.2f}%")

        # 添加股东信息
        if kg_results:
            if not subsidiaries:
                response_parts.append("\n**股东信息**:")
            max_shareholder = max(kg_results, key=lambda x: x.get('final_percentage', 0))
            shareholder_name = max_shareholder['shareholder_name']
            percentage = max_shareholder.get('final_percentage', 0)
            response_parts.append(f"\n**最大股东**: {shareholder_name}, 持股比例: {percentage:.2f}%")

        response_parts.append(f"\n**推理路径**:\n{reasoning_path}")

        return "。".join(response_parts) + "。\n\n（此为本地分析结果）"