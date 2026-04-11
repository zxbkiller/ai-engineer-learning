import sys
from graph_rag.modules.data_loader import DataLoader
from graph_rag.modules.kg_pipeline import KGPipeline
from graph_rag.modules.rag_pipeline import RAGPipeline
from graph_rag.modules.fusion import FusionModule
from graph_rag.modules.llm_generator import LLMGenerator
from graph_rag.utils.logger import get_logger
from graph_rag.config import config

logger = get_logger(__name__)

class GraphRAG:
    """GraphRAG 主程序"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.data_loader = DataLoader()
        self.kg_pipeline = KGPipeline()
        self.rag_pipeline = RAGPipeline()
        self.fusion_module = FusionModule()
        self.llm_generator = LLMGenerator(api_key)

    def initialize(self):
        """初始化所有组件"""
        logger.info("开始初始化 GraphRAG...")

        # 加载数据
        companies = self.data_loader.load_companies()
        relationships = self.data_loader.load_relationships()

        # 连接图谱并初始化
        self.kg_pipeline.connect()
        self.kg_pipeline.clear_graph()  # 清空旧数据
        self.kg_pipeline.init_graph(companies, relationships)

        # 初始化 RAG
        self.rag_pipeline.initialize(companies)

        # 初始化 LLM
        self.llm_generator.initialize()

        logger.info("GraphRAG 初始化完成")

    def query(self, question: str) -> str:
        """处理用户查询"""
        logger.info(f"收到问题: {question}")

        # 1. 从问题中提取公司名（简单方法：查找所有公司名）
        company_name = self._extract_company_name(question)
        if not company_name:
            return "抱歉，我无法从问题中识别出公司名称。请包含完整的公司名称。"

        # 2. 并行执行 RAG 和 KG
        logger.info("执行 RAG 检索...")
        rag_results = self.rag_pipeline.retrieve_by_company_name(company_name)

        logger.info("执行 KG 查询...")
        # 查询股东（谁持有该公司股份）
        kg_results = self.kg_pipeline.find_shareholders(company_name, max_hops=3)
        # 查询子公司（该公司持有哪些公司股份）
        subsidiaries = self.kg_pipeline.find_subsidiaries(company_name, max_hops=3)
        # 获取公司基本信息
        company_info = self.kg_pipeline.get_company_info(company_name)

        # 3. 联合评分
        logger.info("执行联合评分...")
        fusion_result = self.fusion_module.fuse(rag_results, kg_results, question, subsidiaries)

        # 4. 生成推理路径
        reasoning_path = self.fusion_module.get_reasoning_path(kg_results)

        # 5. LLM 生成回答
        logger.info("生成最终回答...")
        answer = self.llm_generator.generate(question, fusion_result, reasoning_path, company_info, subsidiaries)

        return answer

    def _extract_company_name(self, question: str) -> str:
        """从问题中提取公司名"""
        all_companies = self.data_loader.get_all_company_names()

        # 简单匹配：查找问题中是否包含公司名
        for name in all_companies:
            if name in question:
                return name

        return None

    def close(self):
        """关闭连接"""
        self.kg_pipeline.close()

    def run_interactive(self):
        """交互式运行"""
        print("=" * 50)
        print("欢迎使用 GraphRAG 企业股权问答系统")
        print("=" * 50)
        print("输入您的问题（或 'quit' 退出）:\n")

        while True:
            try:
                question = input("> ").strip()

                if not question:
                    continue

                if question.lower() in ['quit', 'exit', 'q']:
                    print("再见！")
                    break

                answer = self.query(question)

                print("\n" + "=" * 50)
                print("【回答】")
                print(answer)
                print("=" * 50 + "\n")

            except KeyboardInterrupt:
                print("\n\n再见！")
                break
            except Exception as e:
                logger.error(f"处理问题时出错: {e}")
                print(f"抱歉，处理您的问题时出现错误: {e}")

        self.close()


def main():
    import os

    # 从环境变量获取 API Key
    api_key = os.environ.get('DASHSCOPE_API_KEY', '')

    # 如果没有设置，尝试从配置读取
    if not api_key and config.llm.api_key:
        api_key = config.llm.api_key

    if not api_key:
        print("警告: 未设置 DASHSCOPE_API_KEY 环境变量，LLM 功能可能受限")
        print("请设置: export DASHSCOPE_API_KEY=your_api_key")

    # 创建并运行 GraphRAG
    app = GraphRAG(api_key=api_key)

    try:
        app.initialize()
        app.run_interactive()
    except Exception as e:
        logger.error(f"系统错误: {e}")
        print(f"系统错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()