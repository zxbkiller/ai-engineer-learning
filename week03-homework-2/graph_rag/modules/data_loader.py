import json
from pathlib import Path
from typing import List, Dict, Any
from graph_rag.utils.logger import get_logger

logger = get_logger(__name__)

class DataLoader:
    """数据加载器"""

    def __init__(self, data_file: str = None):
        if data_file is None:
            data_file = Path(__file__).parent.parent / "data" / "companies.json"
        self.data_file = data_file

    def load_companies(self) -> List[Dict[str, Any]]:
        """加载公司数据"""
        with open(self.data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        logger.info(f"加载了 {len(data['companies'])} 家公司")
        return data['companies']

    def load_relationships(self) -> List[Dict[str, Any]]:
        """加载持股关系"""
        with open(self.data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        logger.info(f"加载了 {len(data['relationships'])} 条持股关系")
        return data['relationships']

    def get_company_by_name(self, name: str) -> Dict[str, Any]:
        """根据公司名获取公司信息"""
        companies = self.load_companies()
        for company in companies:
            if company['name'] == name:
                return company
        return None

    def get_all_company_names(self) -> List[str]:
        """获取所有公司名称"""
        companies = self.load_companies()
        return [c['name'] for c in companies]