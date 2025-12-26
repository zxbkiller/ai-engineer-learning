import os
from typing import Sequence, List, Dict, Any
from llama_index.core import Document, VectorStoreIndex
from llama_index.core import Settings
from llama_index.core.node_parser import SentenceSplitter, TokenTextSplitter, SentenceWindowNodeParser, \
    MarkdownNodeParser
from llama_index.core.schema import BaseNode
from llama_index.llms.openai_like import OpenAILike
from llama_index.embeddings.dashscope import DashScopeEmbedding, DashScopeTextEmbeddingModels
from DirectoryPDFReader import process_pdf_directory, evaluate_splitter


def create_vector_index(nodes: List[BaseNode]) -> VectorStoreIndex:
    """创建向量存储索引"""
    print("=" * 60)
    print("\n开始创建向量索引...")
    try:
        return VectorStoreIndex(nodes)
    except Exception as e:
        print(f"创建向量索引时发生错误: {str(e)}")


def query(query_engine, question: str, show_sources: bool = True) -> Dict[str, Any]:
    """
    执行RAG问答
    Args:
        question: 用户问题
        show_sources: 是否显示来源信息
    Returns:
        包含答案和相关信息的字典
    """
    print(f"\n问题: {question}")
    print("=" * 60)
    try:
        # 执行查询
        response = query_engine.query(question)
        result = {
            "success": True,
            "question": question,
            "answer": str(response),
            "source_nodes": []
        }
        # 获取来源节点信息
        if hasattr(response, 'source_nodes') and response.source_nodes:
            for i, node in enumerate(response.source_nodes):
                source_info = {
                    "node_id": node.node_id,
                    "filename": node.metadata.get('filename', 'Unknown'),
                    "score": getattr(node, 'score', 'N/A'),
                    "content_preview": node.text[:300] + "..." if len(node.text) > 300 else node.text
                }
                result["source_nodes"].append(source_info)
        # 打印结果
        print(f"\n答案:")
        print(f"{response}")
        if show_sources and result["source_nodes"]:
            print(f"\n相关来源 (Top {len(result['source_nodes'])}):")
            print("-" * 40)
            for i, source in enumerate(result["source_nodes"]):
                print(f"\n来源 {i + 1}:")
                print(f"  文件名: {source['filename']}")
                print(f"  相似度得分: {source['score']}")
                print(f"  内容预览: {source['content_preview']}")

        return result

    except Exception as e:
        error_msg = f"查询时发生错误: {str(e)}"
        print(error_msg)
        return {
            "success": False,
            "error": error_msg
        }


def main():
    Settings.llm = OpenAILike(
        model="qwen-plus",
        api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        is_chat_model=True
    )

    Settings.embed_model = DashScopeEmbedding(
        model_name=DashScopeTextEmbeddingModels.TEXT_EMBEDDING_V3,
        embed_batch_size=6,
        embed_input_length=8192
    )
    # 句子切片
    sentence_splitter = SentenceSplitter(
        chunk_size=128,
        chunk_overlap=50
    )

    documents = process_pdf_directory("data")
    print("=" * 10 + "句子切片" + "=" * 10)
    nodes = evaluate_splitter(sentence_splitter, documents)
    query_engine = create_vector_index(nodes).as_query_engine(similarity_top_k=3)
    query(query_engine, "分布式配置中心的重点关注事项是什么？")

    # print("=" * 10 + "Token 切片" + "=" * 10)
    # Token 切片
    splitter = TokenTextSplitter(
        chunk_size=256,
        chunk_overlap=32,
        separator="\n"
    )
    # evaluate_splitter(splitter, documents)

    # print("=" * 10 + "窗口 切片" + "=" * 10)
    sentence_window_splitter = SentenceWindowNodeParser.from_defaults(
        window_size=3,
        window_metadata_key="window",
        original_text_metadata_key="original_text"
    )
    # evaluate_splitter(sentence_window_splitter, documents)

    # print("=" * 10 + "Markdown 切片" + "=" * 10)
    markdown_splitter = MarkdownNodeParser()
    # evaluate_splitter(markdown_splitter, SimpleDirectoryReader("md").load_data())


if __name__ == "__main__":
    main()
