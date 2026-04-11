from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase
from graph_rag.config import config
from graph_rag.utils.logger import get_logger

logger = get_logger(__name__)

class KGPipeline:
    """知识图谱 Pipeline - Neo4j 图谱查询"""

    def __init__(self):
        self.driver = None

    def connect(self):
        """连接 Neo4j"""
        if self.driver is None:
            self.driver = GraphDatabase.driver(
                config.neo4j.host,
                auth=(config.neo4j.username, config.neo4j.password)
            )
            logger.info("Neo4j 连接成功")

    def close(self):
        """关闭连接"""
        if self.driver:
            self.driver.close()
            logger.info("Neo4j 连接已关闭")

    def create_company_node(self, company: Dict[str, Any]):
        """创建公司节点"""
        with self.driver.session() as session:
            session.run(
                """
                MERGE (c:Company {company_id: $company_id})
                SET c.name = $name,
                    c.registration_number = $registration_number,
                    c.industry = $industry,
                    c.description = $description
                """,
                company_id=company['company_id'],
                name=company['name'],
                registration_number=company['registration_number'],
                industry=company['industry'],
                description=company['description']
            )

    def create_relationship(self, rel: Dict[str, Any]):
        """创建持股关系"""
        with self.driver.session() as session:
            session.run(
                """
                MATCH (s:Company {company_id: $shareholder_id})
                MATCH (t:Company {company_id: $company_id})
                MERGE (s)-[r:HOLDS]->(t)
                SET r.share_percentage = $share_percentage,
                    r.share_type = $share_type
                """,
                shareholder_id=rel['shareholder_id'],
                company_id=rel['company_id'],
                share_percentage=rel['share_percentage'],
                share_type=rel['share_type']
            )

    def init_graph(self, companies: List[Dict], relationships: List[Dict]):
        """初始化图谱"""
        logger.info("开始初始化图谱...")
        for company in companies:
            self.create_company_node(company)
        for rel in relationships:
            self.create_relationship(rel)
        logger.info("图谱初始化完成")

    def find_shareholders(self, company_name: str, max_hops: int = 3) -> List[Dict[str, Any]]:
        """查找公司的股东（多跳查询）"""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH path = (s:Company)-[r:HOLDS*1..%d]->(t:Company {name: $company_name})
                WHERE ALL(rel IN r WHERE rel.share_percentage > 0)
                RETURN s.name AS shareholder_name,
                       s.company_id AS shareholder_id,
                       [rel IN r | rel.share_percentage] AS path_percentages,
                       reduce(pct = 1.0, rel IN r | pct * rel.share_percentage / 100) AS final_percentage
                ORDER BY final_percentage DESC
                LIMIT 10
                """ % max_hops,
                company_name=company_name
            )

            shareholders = []
            for record in result:
                shareholders.append({
                    'shareholder_name': record['shareholder_name'],
                    'shareholder_id': record['shareholder_id'],
                    'path_percentages': record['path_percentages'],
                    'final_percentage': record['final_percentage'] * 100  # 转换为百分比
                })

            logger.info(f"找到 {len(shareholders)} 个股东")
            return shareholders

    def find_direct_shareholders(self, company_name: str) -> List[Dict[str, Any]]:
        """查找直接股东"""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (s:Company)-[r:HOLDS]->(t:Company {name: $company_name})
                RETURN s.name AS shareholder_name,
                       s.company_id AS shareholder_id,
                       r.share_percentage AS share_percentage,
                       r.share_type AS share_type
                ORDER BY r.share_percentage DESC
                """,
                company_name=company_name
            )

            shareholders = []
            for record in result:
                shareholders.append({
                    'shareholder_name': record['shareholder_name'],
                    'shareholder_id': record['shareholder_id'],
                    'share_percentage': record['share_percentage'],
                    'share_type': record['share_type']
                })

            return shareholders

    def find_subsidiaries(self, company_name: str, max_hops: int = 3) -> List[Dict[str, Any]]:
        """查找公司的子公司/被持股公司（多跳查询）"""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH path = (s:Company {name: $company_name})-[r:HOLDS*1..%d]->(t:Company)
                WHERE ALL(rel IN r WHERE rel.share_percentage > 0)
                RETURN t.name AS subsidiary_name,
                       t.company_id AS subsidiary_id,
                       [rel IN r | rel.share_percentage] AS path_percentages,
                       reduce(pct = 1.0, rel IN r | pct * rel.share_percentage / 100) AS final_percentage
                ORDER BY final_percentage DESC
                LIMIT 10
                """ % max_hops,
                company_name=company_name
            )

            subsidiaries = []
            for record in result:
                subsidiaries.append({
                    'subsidiary_name': record['subsidiary_name'],
                    'subsidiary_id': record['subsidiary_id'],
                    'path_percentages': record['path_percentages'],
                    'final_percentage': record['final_percentage'] * 100
                })

            logger.info(f"找到 {len(subsidiaries)} 个子公司")
            return subsidiaries

    def get_company_info(self, company_name: str) -> Optional[Dict[str, Any]]:
        """获取公司基本信息"""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (c:Company {name: $company_name})
                RETURN c.company_id AS company_id,
                       c.name AS name,
                       c.registration_number AS registration_number,
                       c.industry AS industry,
                       c.description AS description
                """,
                company_name=company_name
            )

            record = result.single()
            if record:
                return {
                    'company_id': record['company_id'],
                    'name': record['name'],
                    'registration_number': record['registration_number'],
                    'industry': record['industry'],
                    'description': record['description']
                }
            return None

    def find_all_companies(self) -> List[str]:
        """获取所有公司名称"""
        with self.driver.session() as session:
            result = session.run("MATCH (c:Company) RETURN c.name AS name ORDER BY c.name")
            return [record['name'] for record in result]

    def clear_graph(self):
        """清空图谱"""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
        logger.info("图谱已清空")