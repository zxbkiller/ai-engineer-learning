from pathlib import Path
from typing import Sequence, List

from llama_index.core.schema import BaseNode
from llama_index.readers.file import PDFReader
from llama_index.core import Document


def process_pdf_directory(folder_path: str) -> list[Document]:
    """

    :rtype: object
    """
    # 存储所有文档
    all_documents = []
    # 初始化PDF读取器
    pdf_reader = PDFReader()
    # 遍历文件夹中的PDF文件
    folder = Path(folder_path)
    pdf_files = list(folder.glob("*.pdf"))
    if not pdf_files:
        print(f"在文件夹 {folder_path} 中未找到PDF文件")
        return all_documents

    print(f"找到 {len(pdf_files)} 个PDF文件")
    print("=" * 60)

    for pdf_file in pdf_files:
        print(f"\n正在处理文件: {pdf_file.name}")
        print("-" * 40)

        try:
            # 读取PDF文件内容
            documents = pdf_reader.load_data(file=pdf_file)

            # 合并同一PDF的所有页面内容为一个document
            if documents:
                # 将所有页面的文本合并
                combined_text = "\n\n".join([doc.text for doc in documents])

                # 创建单个文档对象
                combined_document = Document(
                    text=combined_text,
                    metadata={
                        "filename": pdf_file.name,
                        "file_path": str(pdf_file),
                        "file_size": pdf_file.stat().st_size,
                        "total_pages": len(documents)
                    }
                )

                print(f"文档信息:")
                print(f"  - 文件名: {pdf_file.name}")
                print(f"  - 总页数: {len(documents)}")
                print(f"  - 文件大小: {pdf_file.stat().st_size} 字节")
                print(f"  - 文本长度: {len(combined_text)} 字符")

                all_documents.append(combined_document)

        except Exception as e:
            print(f"处理文件 {pdf_file.name} 时发生错误: {str(e)}")
            continue

    if not all_documents:
        print("没有成功处理任何PDF文件")
        return all_documents

    print(f"\n总共处理了 {len(all_documents)} 个PDF文件")
    print("=" * 60)
    print("\n开始文本切片...")
    return all_documents


def evaluate_splitter(sentence_splitter, documents: Sequence[Document]) -> List[BaseNode]:
    # 对所有文档进行切片
    all_nodes = []
    for i, document in enumerate(documents):
        print("=" * 20)
        print(
            f"\n正在切片文档 {i + 1}/{len(documents)}: {document.metadata.get('file_name') or document.metadata.get('filename') or 'Unknown'}")
        # 使用SentenceSplitter进行切片
        nodes = sentence_splitter.get_nodes_from_documents([document])
        print(f"生成了 {len(nodes)} 个切片")
        # 打印每个切片的信息
        for j, node in enumerate(nodes):
            print(f"\n  切片 {j + 1}:")
            print(f"    - 切片ID: {node.node_id}")
            print(f"    - 文本长度: {len(node.text)} 字符")
            filename = node.metadata.get('filename') or node.metadata.get('file_name') or 'Unknown'
            print(f"    - 来源文件: {filename}")

            # 打印切片内容的前200个字符作为预览
            # preview = node.text[:200].replace('\n', ' ').strip()
            # if len(node.text) > 200:
            #     preview += "..."
            print(f"    - 内容预览: {node.text}")
        all_nodes.extend(nodes)
    return all_nodes
