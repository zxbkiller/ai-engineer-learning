"""
LlamaIndex与Milvus集成模块
构建向量索引，连接Milvus向量数据库
"""

import logging
from typing import List, Dict, Any

from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.embeddings.dashscope import DashScopeEmbedding, DashScopeTextEmbeddingModels
from llama_index.vector_stores.milvus import MilvusVectorStore

from config import config
from faq_processor import FAQProcessor, Doc2NodeSplitter


class IndexBuilder:
    """LlamaIndex索引构建器
    
    负责构建和管理FAQ向量索引，连接Milvus向量存储
    """

    def __init__(self):
        """初始化索引构建器
        """
        self.logger = logging.getLogger(__name__)
        # 初始化embedding模型
        self.embedding_model = DashScopeEmbedding(
            model_name=DashScopeTextEmbeddingModels.TEXT_EMBEDDING_V3,
            embed_batch_size=6,
            embed_input_length=8192
        )

        # 初始化FAQ处理器
        self.faq_processor = FAQProcessor()

        # 初始化向量存储
        vector_store = MilvusVectorStore(
            uri=config.Milvus.uri,
            collection_name=config.Milvus.collection_name,
            dim=config.Milvus.feature_dimension,
            overwrite=False,  # 每次运行覆盖原有集合（方便测试）
        )
        self.storage_context = StorageContext.from_defaults(vector_store=vector_store)
        self.index = VectorStoreIndex([],
                                      storage_context=self.storage_context,
                                      embed_model=self.embedding_model,
                                      show_progress=True)

    def build_index_from_faq_data(self, faq_data: List[Dict[str, Any]]):
        """从FAQ数据构建向量索引
        
        Args:
            faq_data: FAQ数据列表，每个元素包含faq_id、question、answer等字段
            
        Returns:
            构建完成的向量索引
        """
        self.logger.info("开始构建FAQ向量索引...")

        # 处理FAQ文档，进行语义切分
        processed_docs = self.faq_processor.faq_to_documents(faq_data)

        # 对新文档进行切片
        nodes = Doc2NodeSplitter().get_nodes_from_documents(processed_docs)

        # 创建向量索引
        self.index = VectorStoreIndex(
            nodes,
            storage_context=self.storage_context,
            embed_model=self.embedding_model,
            show_progress=True
        )
        self.logger.info(f"索引构建完成，共处理 {len(processed_docs)} 个文档块")

    def build_index_from_file(self, file_path: str):
        """从文件构建向量索引
        Args:
            file_path: FAQ数据文件路径
            
        Returns:
            构建完成的向量索引
        """
        # 加载FAQ数据
        faq_data = self.faq_processor.load_faq_data(file_path)

        if not faq_data:
            self.logger.error(f"未加载到任何FAQ数据: {file_path}")
            return None

        # 构建索引
        self.build_index_from_faq_data(faq_data)

    def update_index_with_new_data(self, new_faq_data: List[Dict[str, Any]]):
        """向现有索引添加新数据（增量更新）
        
        Args:
            new_faq_data: 新的FAQ数据
            
        Returns:
            更新后的索引

        样例：
         sample_faqs = [
            {
                "faq_id": "faq_011",
                "question": "退货怎么操作？",
                "answer": "您可以在订单完成后7天内申请退货，需要保持商品完好无损。"
            },
            {
                "faq_id": "faq_0012",
                "question": "订单什么时候能发货？",
                "answer": "一般情况下，订单会在支付成功后的1-2个工作日内发货。特殊节假日可能会有延迟。"
            }
        ]
        """
        self.logger.info(f"开始增量更新索引，新增 {len(new_faq_data)} 条FAQ数据")

        # 处理新FAQ文档
        processed_docs = self.faq_processor.faq_to_documents(new_faq_data)
        # 对新文档进行切片
        nodes = Doc2NodeSplitter().get_nodes_from_documents(processed_docs)
        # 插入新节点到现有索引
        self.index.insert_nodes(nodes)
        self.logger.info("索引增量更新完成")


# 示例使用
if __name__ == "__main__":
    import asyncio

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


    async def run_index_builder():
        """在同步环境中运行索引构建器"""
        # 示例FAQ数据
        sample_faqs = [
            {
                "faq_id": "faq_011",
                "question": "退货怎么操作？",
                "answer": "您可以在订单完成后7天内申请退货，需要保持商品完好无损。"
            },
            {
                "faq_id": "faq_0012",
                "question": "订单什么时候能发货？",
                "answer": "一般情况下，订单会在支付成功后的1-2个工作日内发货。特殊节假日可能会有延迟。"
            }
        ]

        # 初始化索引构建器
        builder = IndexBuilder()
        # 构建索引
        builder.build_index_from_file("./data/faq_data.json")
        # builder.refresh_index("./data/faq_data.json")
        # builder.update_index_with_new_data(sample_faqs)

        print("索引构建完成")


    # 运行索引构建
    asyncio.run(run_index_builder())
