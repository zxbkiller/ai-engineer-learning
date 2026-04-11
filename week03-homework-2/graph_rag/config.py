from typing import Optional
from pydantic import BaseModel

class Neo4jConfig(BaseModel):
    """Neo4j 连接配置"""
    host: str = "neo4j://192.168.138.24:7687"
    username: str = "neo4j"
    password: str = "Qwer1234"

class LLMConfig(BaseModel):
    """LLM 配置"""
    api_key: str = ""  # 需要从环境变量或配置获取
    model: str = "qwen-plus"
    base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"

class RAGConfig(BaseModel):
    """RAG 配置"""
    embedding_model: str = "BAAI/bge-small-zh-v1.5"
    top_k: int = 3

class FusionConfig(BaseModel):
    """联合评分配置"""
    alpha: float = 0.4  # RAG 权重

class Config(BaseModel):
    """全局配置"""
    neo4j: Neo4jConfig = Neo4jConfig()
    llm: LLMConfig = LLMConfig()
    rag: RAGConfig = RAGConfig()
    fusion: FusionConfig = FusionConfig()

config = Config()