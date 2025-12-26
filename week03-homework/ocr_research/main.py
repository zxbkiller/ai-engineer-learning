import os

from llama_index.core import Settings
from llama_index.embeddings.dashscope import DashScopeEmbedding, DashScopeTextEmbeddingModels
from llama_index.llms.openai_like import OpenAILike

from ocr_research.ImageOCRReader import ImageOCRReader


def main():
    # 创建 OCR 读取器
    reader = ImageOCRReader(
        use_gpu=False,
        lang='ch',
        confidence_threshold=0.6
    )

    try:
        # 单个文件处理
        documents = reader.load_data_from_directory(
            "./img",
            # include_coordinates=True,
            extra_info={'source': 'manual_upload'}
        )

        for doc in documents:
            print(f"文档ID: {doc.id_}")
            print(f"文字内容预览: {doc.text[:200]}...")
            print(f"元数据: {doc.metadata}")
            print("-" * 50)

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
        from llama_index.core import VectorStoreIndex
        index = VectorStoreIndex.from_documents(documents)
        query_engine = index.as_query_engine()
        print(query_engine.query("Sony的广告语是什么？"))

    except Exception as e:
        print(f"错误: {e}")


if __name__ == "__main__":
    main()
