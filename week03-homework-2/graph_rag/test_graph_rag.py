"""GraphRAG 完整测试脚本"""
import sys
sys.path.insert(0, '.')

from graph_rag.modules.data_loader import DataLoader
from graph_rag.modules.kg_pipeline import KGPipeline
from graph_rag.modules.rag_pipeline import RAGPipeline
from graph_rag.modules.fusion import FusionModule
from graph_rag.modules.llm_generator import LLMGenerator
import os

# 设置 API Key (如果没有设置)
if not os.environ.get('DASHSCOPE_API_KEY'):
    os.environ['DASHSCOPE_API_KEY'] = ''

print("=" * 60)
print("GraphRAG 系统测试")
print("=" * 60)

# 1. 加载数据
print("\n[1] 加载数据...")
loader = DataLoader()
companies = loader.load_companies()
relationships = loader.load_relationships()
print(f"   加载了 {len(companies)} 家公司, {len(relationships)} 条持股关系")

# 2. 初始化图谱
print("\n[2] 初始化 Neo4j 图谱...")
kg = KGPipeline()
kg.connect()
kg.clear_graph()
kg.init_graph(companies, relationships)
print("   图谱初始化完成")

# 3. 查询测试
print("\n[3] 图谱查询测试...")
test_company = "B科技"
shareholders = kg.find_shareholders(test_company, max_hops=3)
print(f"   {test_company} 的股东:")
for s in shareholders:
    pct = s['final_percentage']
    path = s.get('path_percentages', [])
    path_str = ' -> '.join([f'{p}%' for p in path]) if path else '直接'
    print(f"     - {s['shareholder_name']}: {pct:.2f}% (路径: {path_str})")

# 4. RAG 测试
print("\n[4] RAG 检索测试...")
rag = RAGPipeline()
rag.initialize(companies)
results = rag.retrieve_by_company_name("B科技")
print(f"   检索到 {len(results)} 条相关文档")
if results:
    print(f"   最相关: {results[0]['name']} (score: {results[0]['score']:.4f})")

# 5. 联合评分测试
print("\n[5] 联合评分测试...")
fusion = FusionModule()
kg_results = kg.find_shareholders("C投资", max_hops=3)
fusion_result = fusion.fuse(results, kg_results, "C投资的最大股东是谁？")
print("   融合结果:")
for r in fusion_result['fused_results'][:3]:
    print(f"     - {r['name']}: rag={r['rag_score']:.2f}, kg={r['kg_score']:.2f}, final={r['final_score']:.2f}")

print("\n   推理路径:")
print(fusion.get_reasoning_path(kg_results))

# 6. LLM 生成测试（无 API Key 时使用 fallback）
print("\n[6] LLM 生成测试...")
llm = LLMGenerator()
llm.initialize()
answer = llm.generate("C投资的最大股东是谁？", fusion_result, fusion.get_reasoning_path(kg_results))
print("   回答:")
print(f"   {answer[:200]}...")

# 清理
kg.close()

print("\n" + "=" * 60)
print("所有测试完成！")
print("=" * 60)