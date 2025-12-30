"""
FAQ文档处理模块
包含文本语义切分、重叠机制、FAQ数据加载等功能
"""

import json
import logging
from typing import Dict, Any
from typing import List

from llama_index.core import Document
from llama_index.core.node_parser.interface import TextSplitter


class Doc2NodeSplitter(TextSplitter):
    """文本语义切分器
    空实现，一个文档对应一个节点
    """

    def split_text(self, text: str) -> List[str]:
        return [text]


class FAQProcessor:
    """FAQ文档处理器
    
    负责FAQ数据的加载、预处理、语义切分和重叠处理
    """

    def __init__(self):
        """初始化FAQ处理器"""
        self.logger = logging.getLogger(__name__)

    def load_faq_data(self, file_path: str) -> List[Dict[str, Any]]:
        """从JSON文件加载FAQ数据"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if isinstance(data, list):
            faq_list = data
        elif isinstance(data, dict) and 'faqs' in data:
            faq_list = data['faqs']
        else:
            faq_list = [data] if isinstance(data, dict) else []

        # 确保每条记录都有必需字段
        processed_faqs = []
        for i, item in enumerate(faq_list):
            if isinstance(item, dict):
                faq_item = {
                    'faq_id': item.get('faq_id', f'other_{i}'),
                    'question': item.get('question', ''),
                    'answer': item.get('answer', ''),
                    'source': str(file_path)
                }
                processed_faqs.append(faq_item)

        self.logger.info(f"从JSON文件加载了 {len(processed_faqs)} 条FAQ数据")
        return processed_faqs

    def faq_to_documents(self, faq_data: List[Dict[str, Any]]) -> List[Document]:
        """处理FAQ文档，进行语义切分
        
        Args:
            faq_data: 原始FAQ数据列表
            
        Returns:
            处理后的FAQ文档列表，每个文档包含向量化所需的信息
        """
        # 转换为LlamaIndex文档格式
        llama_docs = []
        for faq_item in faq_data:
            llama_doc = Document(
                text=f"{faq_item['question']}\n{faq_item['answer']}",
                doc_id=faq_item['faq_id'],
                extra_info={
                    'faq_id': faq_item['faq_id'],
                    'question': faq_item['question'],
                    'answer': faq_item['answer'],
                    'source': faq_item.get('source', 'Unknown'),
                    'chunk_index': 0,
                    'total_chunks': 1
                }
            )
            llama_docs.append(llama_doc)
        self.logger.info(f"处理完成，共生成 {len(llama_docs)} 个文档块")
        return llama_docs
