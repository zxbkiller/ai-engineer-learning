"""
FAQ检索核心模块
实现用户问题向量化、相似度搜索和结果排序
"""

import logging
from typing import List, Dict, Any

from llama_index.core import VectorStoreIndex, QueryBundle, Settings
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.embeddings.dashscope import DashScopeEmbedding, DashScopeTextEmbeddingModels

from config import config


class FAQRetriever:
    """FAQ检索器
    
    负责用户问题的向量化、相似度搜索和结果排序
    """

    def __init__(self, index: VectorStoreIndex = None):
        """初始化FAQ检索器

        Args:
            index: LlamaIndex向量索引实例
        """
        self.logger = logging.getLogger(__name__)
        self.index = index

        if self.index is None:
            # 如果没有提供索引，尝试从Milvus重建
            self._load_index_from_milvus()

    def _load_index_from_milvus(self):
        """从Milvus加载索引"""
        try:
            from index_builder import IndexBuilder
            # 从向量存储重建索引
            self.index = IndexBuilder().index
            self.logger.info("成功从Milvus加载索引")
        except Exception as e:
            self.logger.error(f"从Milvus加载索引失败: {e}")
            self.index = None

    def retrieve_faq(self, query_text: str, top_k: int = None) -> List[Dict[str, Any]]:
        """检索最相关的FAQ条目
        
        Args:
            query_text: 用户查询文本
            top_k: 返回结果数量，默认使用配置
            
        Returns:
            检索结果列表，每个元素包含faq_id、question、answer、similarity等字段
        """
        if not self.index:
            self.logger.error("索引未初始化")
            return []

        top_k = top_k or config.Search.default_limit

        try:
            # 创建查询束
            query_bundle = QueryBundle(query_str=query_text)

            # 创建检索器
            retriever = VectorIndexRetriever(
                index=self.index,
                embed_model=DashScopeEmbedding(
                    model_name=DashScopeTextEmbeddingModels.TEXT_EMBEDDING_V3,
                    embed_batch_size=6,
                    embed_input_length=8192
                ),
                similarity_top_k=top_k * 2,  # 检索更多结果用于后续处理
                filters=None
            )

            # 执行检索
            nodes = retriever.retrieve(query_bundle)

            # 处理检索结果
            results = []
            for node in nodes:
                # similarity_score = 1.0 - node.score  # 转换为相似度得分（越高越相似）

                # 只返回超过阈值的结果
                if node.score >= config.Search.similarity_threshold:
                    result = {
                        'faq_id': node.metadata.get('faq_id', ''),
                        'question': node.metadata.get('question', ''),
                        'answer': node.metadata.get('answer', ''),
                        'similarity': node.score,
                        'text': node.text,
                        'source': node.metadata.get('source', ''),
                        'chunk_index': node.metadata.get('chunk_index', 0),
                        'total_chunks': node.metadata.get('total_chunks', 1)
                    }
                    results.append(result)

            # 按相似度排序并返回top_k结果
            results.sort(key=lambda x: x['similarity'], reverse=True)
            return results[:top_k]

        except Exception as e:
            self.logger.error(f"FAQ检索失败: {e}")
            return []


# 示例使用
if __name__ == "__main__":
    # 注意：这只是一个示例，实际使用时需要先构建索引

    # os.chdir(os.path.dirname(os.path.abspath(__file__)))
    import asyncio

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    Settings.embed_model = DashScopeEmbedding(
        model_name=DashScopeTextEmbeddingModels.TEXT_EMBEDDING_V3,
        embed_batch_size=6,
        embed_input_length=8192
    )


    async def run_retriever():
        # 初始化检索器（需要先有索引）
        retriever = FAQRetriever()
        # 示例查询
        query = "如何退货？"

        results = retriever.retrieve_faq(query, top_k=3)

        print(f"查询: {query}")
        for i, result in enumerate(results):
            print(f"\n结果 {i}:")
            print(f"FAQ ID: {result['faq_id']}")
            print(f"问题: {result['question']}")
            print(f"答案: {result['answer']}")
            print(f"相似度: {result['similarity']:.4f}")


    asyncio.run(run_retriever())
