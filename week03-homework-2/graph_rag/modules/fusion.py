from typing import List, Dict, Any
from graph_rag.config import config
from graph_rag.utils.logger import get_logger

logger = get_logger(__name__)

class FusionModule:
    """联合评分模块 - 融合 RAG 和 KG 结果"""

    def __init__(self, alpha: float = None):
        self.alpha = alpha or config.fusion.alpha

    def fuse(self, rag_results: List[Dict], kg_results: List[Dict], query: str, subsidiaries: List[Dict] = None) -> Dict[str, Any]:
        """
        融合 RAG 和 KG 结果

        Args:
            rag_results: RAG 检索结果
            kg_results: KG 股东查询结果
            query: 用户查询
            subsidiaries: KG 子公司查询结果

        Returns:
            融合后的结果
        """
        if subsidiaries is None:
            subsidiaries = []

        # 归一化 RAG 分数
        normalized_rag = self._normalize_rag_scores(rag_results)

        # 归一化 KG 分数（基于持股比例）
        normalized_kg = self._normalize_kg_scores(kg_results)

        # 融合
        fused_results = self._merge_results(normalized_rag, normalized_kg)

        logger.info(f"融合完成，返回 {len(fused_results)} 条结果")
        return {
            'rag_results': rag_results,
            'kg_results': kg_results,
            'subsidiaries': subsidiaries,
            'fused_results': fused_results,
            'query': query
        }

    def _normalize_rag_scores(self, results: List[Dict]) -> Dict[str, float]:
        """归一化 RAG 分数"""
        if not results:
            return {}

        max_score = max(r.get('score', 0) for r in results)
        if max_score == 0:
            return {r['name']: 0 for r in results}

        return {
            r['name']: r.get('score', 0) / max_score
            for r in results
        }

    def _normalize_kg_scores(self, results: List[Dict]) -> Dict[str, float]:
        """归一化 KG 分数（基于持股比例）"""
        if not results:
            return {}

        max_pct = max(r.get('final_percentage', 0) for r in results)
        if max_pct == 0:
            return {r['shareholder_name']: 0 for r in results}

        return {
            r['shareholder_name']: r.get('final_percentage', 0) / max_pct
            for r in results
        }

    def _merge_results(self, rag_scores: Dict[str, float], kg_scores: Dict[str, float]) -> List[Dict]:
        """合并并计算最终分数"""
        all_names = set(rag_scores.keys()) | set(kg_scores.keys())

        merged = []
        for name in all_names:
            rag_s = rag_scores.get(name, 0)
            kg_s = kg_scores.get(name, 0)

            # 联合评分: α * rag_score + (1-α) * kg_score
            final_score = self.alpha * rag_s + (1 - self.alpha) * kg_s

            merged.append({
                'name': name,
                'rag_score': rag_s,
                'kg_score': kg_s,
                'final_score': final_score,
                'source': self._get_source(rag_s, kg_s)
            })

        # 按最终分数排序
        merged.sort(key=lambda x: x['final_score'], reverse=True)
        return merged

    def _get_source(self, rag_score: float, kg_score: float) -> str:
        """判断结果来源"""
        if rag_score > 0 and kg_score > 0:
            return "RAG+KG"
        elif kg_score > 0:
            return "KG"
        elif rag_score > 0:
            return "RAG"
        return "NONE"

    def get_reasoning_path(self, kg_results: List[Dict]) -> str:
        """生成推理路径文本"""
        if not kg_results:
            return "无图谱数据"

        paths = []
        for i, result in enumerate(kg_results[:5], 1):
            shareholder = result['shareholder_name']
            percentages = result.get('path_percentages', [])
            final_pct = result.get('final_percentage', 0)

            if percentages:
                path_str = " → ".join([f"{p}%" for p in percentages])
                paths.append(f"{i}. {shareholder}: {path_str} = {final_pct:.2f}%")
            else:
                paths.append(f"{i}. {shareholder}: 直接持股 {final_pct:.2f}%")

        return "\n".join(paths)