# FAQ检索系统使用说明

## 项目概述

基于Milvus向量数据库和LlamaIndex框架的高性能FAQ检索系统，支持自然语言查询、语义切分、知识库管理和检索等功能。

## 核心功能

1. **自然语言FAQ检索**：用户输入自然语言问题，系统返回最相关的FAQ条目
2. **语义切分**：对FAQ内容进行切分，保留上下文完整性
3. **向量检索**：使用向量相似度匹配，提升检索准确性
4. **RESTful API**：提供标准化的API接口
5. **知识库管理**：支持FAQ数据的加载和索引构建

## 系统架构

- **数据层**：Milvus向量数据库
- **索引层**：LlamaIndex框架
- **服务层**：FastAPI
- **模型层**：DashScope embedding模型

## 安装部署

### 1. 环境要求

- Python 3.12+
- Milvus向量数据库

## 配置说明

### 配置文件

`config.py` 包含以下配置项：

#### Milvus配置
- `MILVUS_URI`: Milvus服务器地址，默认 `http://192.168.138.24:19530`
- `MILVUS_COLLECTION_NAME`: 集合名称，默认 `faq_collection`
- `MILVUS_INDEX_TYPE`: 索引类型，默认 `IVF_FLAT`
- `MILVUS_METRIC_TYPE`: 距离度量类型，默认 `COSINE`
- `MILVUS_NLIST`: 索引参数，默认 `1024`

#### Embedding模型配置
- `EMBEDDING_MODEL`: embedding模型名称，默认 `text-embedding-v3`
- `FEATURE_DIMENSION`: 向量维度，默认 `1024`
- `EMBEDDING_BATCH_SIZE`: 批处理大小，默认 `32`

#### 搜索配置
- `SEARCH_LIMIT`: 默认返回结果数，默认 `3`
- `SIMILARITY_THRESHOLD`: 相似度阈值，默认 `0.5`
- `OUTPUT_FIELDS`: 搜索返回字段，默认 `["faq_id", "question", "answer", "source"]`

#### FAQ处理配置
- `MAX_CHUNK_LENGTH`: 最大文本块长度，默认 `200`
- `OVERLAP_RATIO`: 重叠比例，默认 `0.15`
- `CHUNK_SEPARATOR`: 文本块分隔符，默认 `\n`

#### API配置
- `API_HOST`: API服务器主机，默认 `0.0.0.0`
- `API_PORT`: API服务器端口，默认 `8000`
- `DEBUG`: 调试模式，默认 `False`

#### 知识库配置
- `FAQ_FILE_PATH`: FAQ数据文件路径，默认 `./data/faq_data.json`

### 环境变量

可通过环境变量覆盖配置：

```bash
export MILVUS_URI=http://your-milvus-server:19530
export EMBEDDING_MODEL=text-embedding-v3
export FAQ_FILE_PATH=./data/faq_data.json
```

## API接口

### 1. FAQ查询接口

**接口**: `POST /api/faq/query`

**请求参数**:
```json
{
  "query": "如何退货？",
  "top_k": 3
}
```

**响应示例**:
```json
{
  "code": 200,
  "message": "查询成功",
  "data": [
    {
      "faq_id": "faq_001",
      "question": "如何退货？",
      "answer": "您可以在订单完成后7天内申请退货...",
      "similarity": 0.9234
    }
  ]
}
```

### 2. 主页接口

**接口**: `GET /`

**响应示例**:
```json
{
  "message": "欢迎使用FAQ检索系统API",
  "docs": "/docs",
  "redoc": "/redoc"
}
```

## FAQ数据格式

### JSON格式

```json
{
  "faqs": [
    {
      "faq_id": "faq_001",
      "question": "如何退货？",
      "answer": "您可以在订单完成后7天内申请退货，需要保持商品完好无损。"
    }
  ]
}
```

支持JSON格式的FAQ数据文件，包含faq_id、question、answer等字段。



## 项目结构

```
milvus_faq/
├── main.py              # 主入口文件
├── config.py            # 系统配置
├── faq_processor.py     # FAQ文档处理
├── index_builder.py     # LlamaIndex构建器
├── faq_retriever.py     # FAQ检索器
├── api.py               # REST API接口
├── data/                # FAQ数据文件
│   └── faq_data.json
└── README.md            # 使用说明
```
