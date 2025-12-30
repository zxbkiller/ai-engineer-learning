"""
系统配置文件
包含Milvus连接、embedding模型、搜索参数等配置
支持环境变量覆盖
"""

import os
from typing import Dict, Any, List


class Config:
    """系统配置类"""
    
    # Milvus配置
    class Milvus:
        uri = os.getenv("MILVUS_URI", "http://192.168.138.24:19530")  # Milvus服务器地址
        collection_name = os.getenv("MILVUS_COLLECTION_NAME", "faq_collection")
        feature_dimension = int(os.getenv("FEATURE_DIMENSION", "1024"))
        index_type = os.getenv("MILVUS_INDEX_TYPE", "IVF_FLAT")  # 索引类型
        metric_type = os.getenv("MILVUS_METRIC_TYPE", "COSINE")  # 距离度量类型
        index_params = {
            "nlist": int(os.getenv("MILVUS_NLIST", "1024"))  # 索引参数
        }
    

    
    # 搜索配置
    class Search:
        default_limit = int(os.getenv("SEARCH_LIMIT", "3"))  # 默认返回结果数
        similarity_threshold = float(os.getenv("SIMILARITY_THRESHOLD", "0.5"))  # 相似度阈值
        output_fields = ["faq_id", "question", "answer", "source"]  # 搜索返回字段
    
    # FAQ处理配置
    class FaqProcessing:
        max_chunk_length = int(os.getenv("MAX_CHUNK_LENGTH", "200"))  # 最大文本块长度
        overlap_ratio = float(os.getenv("OVERLAP_RATIO", "0.15"))  # 重叠比例
        chunk_separator = os.getenv("CHUNK_SEPARATOR", "\n")  # 文本块分隔符
    
    # API配置
    class Api:
        host = os.getenv("API_HOST", "127.0.0.1")
        port = int(os.getenv("API_PORT", "8000"))
        debug = os.getenv("DEBUG", "False").lower() == "true"
    
    # 知识库配置
    class KnowledgeBase:
        faq_file_path = os.getenv("FAQ_FILE_PATH", "./data/faq_data.json")
        auto_reload = os.getenv("AUTO_RELOAD", "True").lower() == "true"
        reload_interval = int(os.getenv("RELOAD_INTERVAL", "3600"))  # 热更新检查间隔（秒）


# 创建全局配置实例
config = Config()