# GraphRAG 多跳问答系统设计文档

**日期**: 2026-04-11
**主题**: 融合文档检索与图谱推理的多跳问答系统

---

## 1. 项目概述

构建一个融合文档检索（RAG）与知识图谱推理（KG）的多跳问答系统，用于回答企业股权相关问题。

**核心场景**: 用户问"A公司的最大股东是谁？"，系统通过 RAG 检索文档信息 + KG 图谱推理股权关系，生成带可解释性的回答。

---

## 2. 系统架构

```
GraphRAG CLI → Query Processor → [并行执行]
                                  ↓                    ↓
                            RAG Pipeline        KG Pipeline
                            (LlamaIndex)         (Neo4j)
                                  ↓                    ↓
                            文档结果            图谱路径
                                  ↓                    ↓
                            Score Fusion Module ← 联合评分
                                  ↓
                            LLM Generator
                            (阿里百炼)
                                  ↓
                            最终回答 + 推理路径
```

---

## 3. 技术选型

| 组件 | 技术 | 说明 |
|------|------|------|
| 框架 | LangChain | LLM 应用开发框架 |
| 图数据库 | Neo4j | 企业股权图谱存储 |
| 文档索引 | LlamaIndex | RAG 文档检索 |
| LLM | 阿里百炼 (langchain-alibaba) | 生成回答 |
| 向量模型 | BAAI/bge-small-zh-v1.5 | 中文embedding |

---

## 4. 数据模型

### 4.1 公司节点 (Company)
```python
{
    "company_id": str,        # 唯一标识
    "name": str,              # 公司名称
    "registration_number": str,  # 注册号
    "industry": str,          # 所属行业
    "description": str,       # 公司描述（用于RAG）
}
```

### 4.2 持股关系 (HOLDS)
```python
{
    "shareholder_id": str,   # 股东公司ID
    "company_id": str,       # 被持股公司ID
    "share_percentage": float, # 持股比例
    "share_type": str,       # 股份类型（自然人/法人）
}
```

### 4.3 测试数据（10家公司，3层持股关系）

```
A集团 ──60%──→ B科技 ──30%──→ C投资 ──15%──→ H实业
│                │
│                └────40%──→ D医疗
│
├────25%──→ E金融
│
└────35%──→ F控股 ──50%──→ G贸易
                        └────20%──→ I物流

另有独立公司 J制造
```

**持股路径示例**:
- A集团 直接持股 B科技 60%
- A集团 间接持股 C投资: 60% × 30% = 18%
- A集团 间接持股 H实业: 60% × 30% × 15% = 2.7%

---

## 5. 核心模块设计

### 5.1 RAG Pipeline

- **文档**: 每家公司一段描述文本，存储在公司 description 字段
- **索引**: 使用 LlamaIndex + bge-small-zh-v1.5
- **检索**: 返回 Top-3 相关公司描述

### 5.2 KG Pipeline

1. 根据公司名定位目标节点
2. 递归查询所有直接或间接持股关系（最大3跳）
3. 计算最终持股比例（路径乘法）
4. 排序获取最大股东

**Cypher 查询示例**:
```cypher
MATCH path = (s:Company)-[r:HOLDS*1..3]->(t:Company {name: 'A集团'})
WHERE ALL(rel IN r WHERE rel.share_percentage > 0)
RETURN s.name AS shareholder,
       reduce(pct = 1.0, rel IN r | pct * rel.share_percentage / 100) AS final_percentage
ORDER BY final_percentage DESC
LIMIT 5
```

### 5.3 联合评分机制

```
final_score = α × rag_score + (1-α) × kg_score

参数:
- α = 0.4（RAG权重，可配置）
- kg_score: 基于持股比例归一化
- rag_score: LlamaIndex 返回的相似度
```

### 5.4 错误传播防护

- **多源验证**: RAG 和 KG 结果相互校验
- **置信度标注**: LLM 输出时标注答案置信度
- **推理路径展示**: 文本形式展示推理链

---

## 6. Neo4j 连接配置

```
HOST: neo4j://192.168.138.24:7687
USERNAME: neo4j
PASSWORD: Qwer1234
```

---

## 7. CLI 交互设计

```
$ python -m graph_rag.main
欢迎使用 GraphRAG 企业股权问答系统
输入您的问题（或 'quit' 退出）:

> A集团的最大股东是谁？
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
【推理路径】
1. 检索相关公司文档...
2. 查询股权图谱...
3. 分析持股关系...
4. 计算最终受益人...

【回答】
根据股权图谱分析，A集团的最大股东是 A集团 本身（直接持股100%，为母公司）。

【补充信息】
- B科技: A集团持股60%
- E金融: A集团持股25%
- F控股: A集团持股35%
（其他股东持股比例较低）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
>
```

---

## 8. 文件结构

```
graph_rag/
├── __init__.py
├── main.py                    # CLI 入口
├── config.py                  # 配置（Neo4j连接、LLM配置）
├── data/
│   └── companies.json        # 公司数据 + 持股关系
├── modules/
│   ├── __init__.py
│   ├── data_loader.py        # 数据加载与初始化
│   ├── rag_pipeline.py       # RAG 检索模块
│   ├── kg_pipeline.py        # 图谱查询模块
│   ├── fusion.py             # 联合评分
│   └── llm_generator.py      # LLM 生成回答
└── utils/
    ├── __init__.py
    └── logger.py             # 日志工具
```

---

## 9. 验收标准

1. **数据初始化**: 成功向 Neo4j 导入 10 家公司及持股关系
2. **RAG 检索**: 根据问题检索相关公司文档
3. **KG 查询**: 正确执行多跳持股关系查询
4. **联合评分**: 融合 RAG 和 KG 结果
5. **LLM 生成**: 生成带推理路径的回答
6. **CLI 交互**: 命令行交互正常，支持多轮对话

---

## 10. 后续工作

创建详细的实现计划（Implementation Plan）