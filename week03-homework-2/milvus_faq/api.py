"""
FAQ检索系统REST API
使用FastAPI框架实现RESTful接口
"""

import logging
from typing import List, Optional

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from config import config
from faq_retriever import FAQRetriever
from index_builder import IndexBuilder

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# 定义请求和响应模型
class QueryRequest(BaseModel):
    """查询请求模型"""
    query: str
    top_k: Optional[int] = config.Search.default_limit


class QueryResponseItem(BaseModel):
    """单个查询响应项模型"""
    faq_id: str
    question: str
    answer: str
    similarity: float


class QueryResponse(BaseModel):
    """查询响应模型"""
    code: int
    message: str
    data: List[QueryResponseItem]


# 创建FastAPI应用
app = FastAPI(
    title="FAQ检索系统API",
    description="基于Milvus和LlamaIndex的FAQ检索系统",
    version="1.0.0"
)

# 全局变量，用于存储索引和检索器实例
faq_retriever: Optional[FAQRetriever] = None
index_builder: Optional[IndexBuilder] = None


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化组件"""
    global faq_retriever, index_builder
    logger.info("正在初始化FAQ检索系统...")
    # 初始化索引构建器
    logger.info("从现有Milvus集合加载索引")
    index_builder = IndexBuilder()
    faq_retriever = FAQRetriever(index_builder.index)
    logger.info("===============")
    logger.info("==初始化完成！===")
    logger.info("===============")


@app.post("/api/faq/query", response_model=QueryResponse)
async def query_faq(request: QueryRequest):
    """FAQ查询接口
    
    接收用户自然语言问题，返回最相关的FAQ条目
    """
    try:
        if not faq_retriever:
            raise HTTPException(status_code=500, detail="FAQ检索系统未初始化")

        if not request.query.strip():
            raise HTTPException(status_code=400, detail="查询文本不能为空")

        # 执行FAQ检索
        results = faq_retriever.retrieve_faq(request.query, request.top_k)

        # 构造响应数据
        response_items = []
        for result in results:
            item = QueryResponseItem(
                faq_id=result['faq_id'],
                question=result['question'],
                answer=result['answer'],
                similarity=result['similarity']
            )
            response_items.append(item)

        return QueryResponse(
            code=200,
            message="查询成功",
            data=response_items
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询FAQ时发生错误: {e}")
        raise HTTPException(status_code=500, detail=f"查询FAQ时发生错误: {str(e)}")


@app.get("/")
async def root():
    """根路径，返回API文档链接"""
    return {
        "message": "欢迎使用FAQ检索系统API",
        "docs": "/docs",
        "redoc": "/redoc"
    }


# 如果直接运行此文件，则启动服务器
if __name__ == "__main__":
    uvicorn.run(
        app,
        host=config.Api.host,
        port=config.Api.port,
        reload=config.Api.debug
    )
