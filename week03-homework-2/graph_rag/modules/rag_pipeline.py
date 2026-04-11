from typing import List, Dict, Any
from llama_index.core import Document, VectorStoreIndex
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core import Settings
from graph_rag.config import config
from graph_rag.utils.logger import get_logger

logger = get_logger(__name__)

class RAGPipeline:
    """RAG Pipeline - 文档检索"""

    def __init__(self):
        self.embed_model = None
        self.index = None

    def initialize(self, companies: List[Dict[str, Any]]):
        """初始化 RAG 索引"""
        logger.info("初始化 RAG 索引...")

        # 设置 embedding 模型
        self.embed_model = HuggingFaceEmbedding(
            model_name=config.rag.embedding_model
        )
        Settings.embed_model = self.embed_model

        # 创建文档
        documents = []
        for company in companies:
            doc = Document(
                text=company['description'],
                doc_id=company['company_id'],
                metadata={
                    'company_id': company['company_id'],
                    'name': company['name'],
                    'industry': company['industry']
                }
            )
            documents.append(doc)

        # 创建索引
        self.index = VectorStoreIndex.from_documents(documents)
        logger.info(f"RAG 索引创建完成，共 {len(documents)} 篇文档")

    def retrieve(self, query: str, top_k: int = None) -> List[Dict[str, Any]]:
        """检索相关文档"""
        if top_k is None:
            top_k = config.rag.top_k

        if self.index is None:
            logger.warning("RAG 索引未初始化，返回空结果")
            return []

        # 查询
        retriever = self.index.as_retriever(similarity_top_k=top_k)
        results = retriever.retrieve(query)

        # 格式化结果
        retrieved_docs = []
        for result in results:
            # 获取 node_id，处理不同版本兼容性问题
            try:
                node_id = result.node.node_id
            except AttributeError:
                try:
                    node_id = result.node.id_
                except AttributeError:
                    node_id = result.node.id

            retrieved_docs.append({
                'company_id': node_id,
                'name': result.node.metadata.get('name', ''),
                'industry': result.node.metadata.get('industry', ''),
                'description': result.node.text,
                'score': result.score
            })

        logger.info(f"RAG 检索返回 {len(retrieved_docs)} 条结果")
        return retrieved_docs

    def retrieve_by_company_name(self, company_name: str) -> List[Dict[str, Any]]:
        """根据公司名检索该公司描述"""
        query = f"关于 {company_name} 公司的信息"
        return self.retrieve(query, top_k=1)