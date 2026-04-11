# MCP多代理文章自动编写系统设计

## 项目概述

开发一个基于MCP (Model Context Protocol) 的多agent系统，能够协作完成文章写作任务。系统包含四个专业化agent，通过迭代式工作流完成从研究到最终成稿的完整流程。

## 输入输出

- **输入**：用户问题（如"帮我写一篇关于AI Agent的文章"）
- **输出**：完成的文章文档和执行过程记录

## 技术选型

- **LLM**：Claude (Anthropic)
- **编排框架**：LangGraph (使用预定义LCEL组件)
- **搜索工具**：Brave Search MCP Server
- **编程语言**：Python

## 系统架构

### 工作流图（文字版）

```
用户输入
    │
    ▼
┌──────────────────────────────────────────────────────────┐
│                    迭代式工作流                           │
│                                                          │
│  1. Research Agent                                       │
│     - 使用Brave Search MCP搜索                          │
│     - 输出结构化研究资料                                 │
│                                                          │
│  2. Writing Agent                                        │
│     - 接收研究资料                                       │
│     - 生成文章初稿                                       │
│     - 如需更多信息 → 请求Research补充                    │
│                                                          │
│  3. Review Agent                                         │
│     - 接收初稿                                           │
│     - 检查质量/逻辑/完整性                               │
│     - 不通过 → 返回Writing修改（循环）                    │
│     - 通过 → 进入Polishing                               │
│                                                          │
│  4. Polishing Agent                                      │
│     - 优化语言和风格                                     │
│     - 输出最终文章                                       │
└──────────────────────────────────────────────────────────┘
    │
    ▼
最终文章 + 执行记录 + 异常处理日志
```

## Agent详细设计

### 1. Research Agent

**职责**：
- 理解用户写作需求
- 使用Brave Search MCP进行网络搜索
- 整理和结构化研究资料

**输入**：用户请求
**输出**：结构化研究资料（包含主题相关的事实、数据、引用来源等）

**工具**：
- Brave Search MCP（网络搜索）

### 2. Writing Agent

**职责**：
- 基于研究资料生成文章初稿
- 根据审核反馈修改文章
- 如需更多信息可请求Research Agent补充

**输入**：研究资料 或 审核反馈
**输出**：文章草稿

**工具**：Claude LLM（生成能力）

### 3. Review Agent

**职责**：
- 检查文章内容质量
- 验证逻辑一致性
- 检查完整性
- 提供修改建议

**输入**：文章草稿
**输出**：审核结果 `{pass: bool, feedback: str}`

**循环逻辑**：
- 审核不通过时，将feedback返回给Writing Agent重新修改
- 设置最大迭代次数防止无限循环

**工具**：Claude LLM（分析能力）

### 4. Polishing Agent

**职责**：
- 优化语言表达
- 统一文章风格
- 检查语法和用词

**输入**：通过审核的文章
**输出**：最终润色文章

**工具**：Claude LLM（润色能力）

## 状态管理

```python
class AgentState(TypedDict):
    user_request: str           # 用户原始请求
    iteration: int              # 当前迭代次数
    research_data: dict         # 研究结果
    draft: str                  # 当前版本初稿
    review_result: dict         # 审核结果 {pass: bool, feedback: str}
    final_article: str          # 最终文章
    execution_log: list        # 执行过程记录
    error_log: list             # 错误和重试日志
```

## 重试机制（选做）

### 一级重试：相同Agent重新执行
- 最多2次
- 适用于：Agent执行失败或结果不符合预期

### 二级重试：切换备用Agent
- 审核始终不通过时，使用更严格的审核标准
- 记录所有重试尝试

### 三级重试：请求用户补充
- 当需要用户额外信息时
- 暂停工作流，等待用户输入

### 异常处理日志

所有重试过程需记录在最终文档的"异常处理日志"部分，包含：
- 重试时间
- 重试原因
- 重试结果

## 模块设计

### 主模块结构

```
multi-agent/
├── main.py                 # 入口文件
├── agents/
│   ├── __init__.py
│   ├── research.py         # Research Agent
│   ├── writing.py          # Writing Agent
│   ├── review.py           # Review Agent
│   └── polishing.py        # Polishing Agent
├── graph/
│   ├── __init__.py
│   └── workflow.py         # LangGraph工作流定义
├── tools/
│   ├── __init__.py
│   └── mcp_tools.py        # MCP工具封装
├── state/
│   ├── __init__.py
│   └── schema.py           # 状态定义
└── utils/
    ├── __init__.py
    └── logger.py           # 日志工具
```

### 核心函数

1. `create_research_agent()` - 创建Research Agent
2. `create_writing_agent()` - 创建Writing Agent
3. `create_review_agent()` - 创建Review Agent
4. `create_polishing_agent()` - 创建Polishing Agent
5. `create_article_workflow()` - 创建完整工作流
6. `run_article_system(user_request)` - 入口函数

## 执行记录输出

系统输出包含：
1. **最终文章**：润色后的完整文章
2. **执行过程记录**：每个Agent的执行步骤和时间
3. **异常处理日志**：重试记录（选做）

## 验收标准

1. 用户输入写作需求后，系统能完整执行4个Agent的协作流程
2. Research Agent能成功调用Brave Search获取搜索结果
3. Writing Agent能生成结构合理的文章初稿
4. Review Agent能正确判断文章是否通过审核
5. 审核不通过时能返回Writing Agent修改，形成循环
6. Polishing Agent能输出语言流畅的最终文章
7. 系统能输出完整的执行过程记录
8. 扩展：三级重试机制能正确记录异常处理日志