"""
多标准检索和融合算法模块
支持多标准体系的向量检索、BM25检索和结果融合
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from collections import defaultdict
import math

from neo4j import GraphDatabase
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from translation_service import TranslationService


@dataclass
class RetrievalResult:
    """检索结果"""
    id: str
    score: float
    file: str
    title_path: str
    text: str
    chunk_type: str = "section"
    standard: str = ""
    language: str = ""
    source_file: str = ""


class MultiStandardRetriever:
    """多标准检索器"""
    
    def __init__(self, cfg: Dict[str, Any]):
        self.cfg = cfg
        self.standards_cfg = cfg.get('standards', {})
        self.neo_cfg = cfg['neo4j']
        self.chat_cfg = cfg.get('chat', {})
        
        # 初始化Neo4j驱动
        self.driver = GraphDatabase.driver(
            self.neo_cfg['uri'], 
            auth=(self.neo_cfg['user'], self.neo_cfg['password'])
        )
        
        # 初始化翻译服务
        self.translation_service = TranslationService(cfg)
        
        # 初始化HTTP客户端（用于获取embeddings）
        if 'embeddings' in cfg:
            embed_cfg = cfg['embeddings']
            self.embed_client = httpx.Client(
                base_url=embed_cfg['base_url'].rstrip('/'),
                timeout=120,
                headers={'Authorization': f'Bearer {embed_cfg["api_key"]}'}
            )
            self.embed_model = embed_cfg['model']
        else:
            self.embed_client = None

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException, httpx.ConnectError))
    )
    def get_embedding(self, text: str) -> List[float]:
        """获取文本的嵌入向量"""
        if not self.embed_client:
            raise ValueError("Embedding client not initialized")
            
        payload = {
            'model': self.embed_model,
            'input': [text],
        }
        response = self.embed_client.post('/embeddings', json=payload)
        response.raise_for_status()
        
        data = response.json()
        return data['data'][0]['embedding']

    def vector_query_standard(self, standard: str, query_vec: List[float], top_k: int) -> List[RetrievalResult]:
        """对特定标准进行向量检索"""
        standard_cfg = self.standards_cfg.get(standard, {})
        vector_index = standard_cfg.get('vector_collection', f'{standard.lower()}_chunks')
        database = self.neo_cfg.get('database')
        
        with self.driver.session(database=database) if database else self.driver.session() as s:
            try:
                res = s.run(
                    f"CALL db.index.vector.queryNodes('{vector_index}', $k, $q) YIELD node, score "
                    f"RETURN node.id AS id, score, node.file AS file, node.title_path AS title_path, "
                    f"node.text AS text, node.chunk_type AS chunk_type, node.standard AS standard, "
                    f"node.language AS language, node.source_file AS source_file",
                    k=top_k,
                    q=query_vec,
                )
                
                results = []
                for r in res:
                    results.append(RetrievalResult(
                        id=r['id'],
                        score=r['score'],
                        file=r['file'],
                        title_path=r['title_path'],
                        text=r['text'],
                        chunk_type=r.get('chunk_type', 'section'),
                        standard=r.get('standard', standard),
                        language=r.get('language', ''),
                        source_file=r.get('source_file', '')
                    ))
                
                return results
                
            except Exception as e:
                logging.error(f"Vector query failed for standard {standard}: {e}")
                return []

    def bm25_query_standard(self, standard: str, query: str, top_k: int) -> List[RetrievalResult]:
        """对特定标准进行BM25检索"""
        standard_cfg = self.standards_cfg.get(standard, {})
        fulltext_index = standard_cfg.get('fulltext_index', f'{standard.lower()}_fulltext')
        database = self.neo_cfg.get('database')
        label = f"{standard}_Chunk"
        
        def _run_fulltext() -> List[Dict[str, Any]]:
            with self.driver.session(database=database) if database else self.driver.session() as s:
                res = s.run(
                    f"CALL db.index.fulltext.queryNodes('{fulltext_index}', $q) YIELD node, score "
                    f"RETURN node.id AS id, score, node.file AS file, node.title_path AS title_path, "
                    f"node.text AS text, node.chunk_type AS chunk_type, node.standard AS standard, "
                    f"node.language AS language, node.source_file AS source_file "
                    f"LIMIT $k",
                    q=query, k=top_k
                )
                return [
                    {
                        'id': r['id'], 'score': r['score'], 'file': r['file'], 
                        'title_path': r['title_path'], 'text': r['text'], 
                        'chunk_type': r.get('chunk_type', 'section'),
                        'standard': r.get('standard', standard),
                        'language': r.get('language', ''),
                        'source_file': r.get('source_file', '')
                    }
                    for r in res
                ]
        
        try:
            rows = _run_fulltext()
        except Exception:
            # 如果索引不存在，尝试创建索引
            try:
                with self.driver.session(database=database) if database else self.driver.session() as s:
                    s.run(f"CREATE FULLTEXT INDEX {fulltext_index} IF NOT EXISTS FOR (c:{label}) ON [c.title_path, c.text]")
                rows = _run_fulltext()
            except Exception:
                # 如果还是失败，使用基本查询
                with self.driver.session(database=database) if database else self.driver.session() as s:
                    res = s.run(
                        f"MATCH (c:{label}) WHERE c.text CONTAINS $q OR c.title_path CONTAINS $q "
                        f"RETURN c.id AS id, c.file AS file, c.title_path AS title_path, "
                        f"c.text AS text, c.chunk_type AS chunk_type, c.standard AS standard, "
                        f"c.language AS language, c.source_file AS source_file LIMIT $k",
                        q=query, k=top_k
                    )
                    rows = [
                        {
                            'id': r['id'], 'score': 0.0, 'file': r['file'], 
                            'title_path': r['title_path'], 'text': r['text'], 
                            'chunk_type': r.get('chunk_type', 'section'),
                            'standard': r.get('standard', standard),
                            'language': r.get('language', ''),
                            'source_file': r.get('source_file', '')
                        }
                        for r in res
                    ]
        
        return [RetrievalResult(**row) for row in rows]

    def minmax_normalize(self, scores: Dict[str, float]) -> Dict[str, float]:
        """MinMax归一化分数"""
        if not scores:
            return {}
        
        values = list(scores.values())
        min_val = min(values)
        max_val = max(values)
        
        if max_val == min_val:
            return {k: 1.0 for k in scores}
        
        return {k: (v - min_val) / (max_val - min_val) for k, v in scores.items()}

    def hybrid_fusion(self, vector_results: List[RetrievalResult], 
                     bm25_results: List[RetrievalResult], 
                     alpha: float = 0.7) -> List[RetrievalResult]:
        """混合融合向量检索和BM25检索结果"""
        
        # 收集所有分数
        vector_scores = {r.id: r.score for r in vector_results}
        bm25_scores = {r.id: r.score for r in bm25_results}
        
        # 归一化分数
        vector_normalized = self.minmax_normalize(vector_scores)
        bm25_normalized = self.minmax_normalize(bm25_scores)
        
        # 混合分数
        hybrid_scores: Dict[str, float] = {}
        all_ids = set(vector_normalized.keys()) | set(bm25_normalized.keys())
        
        for doc_id in all_ids:
            v_score = vector_normalized.get(doc_id, 0.0)
            b_score = bm25_normalized.get(doc_id, 0.0)
            hybrid_scores[doc_id] = alpha * v_score + (1 - alpha) * b_score
        
        # 构建结果映射
        id_to_result: Dict[str, RetrievalResult] = {}
        for r in vector_results:
            id_to_result[r.id] = r
        for r in bm25_results:
            if r.id not in id_to_result:
                id_to_result[r.id] = r
        
        # 更新分数并排序
        results = []
        for doc_id, score in hybrid_scores.items():
            if doc_id in id_to_result:
                result = id_to_result[doc_id]
                result.score = score
                results.append(result)
        
        results.sort(key=lambda x: x.score, reverse=True)
        return results

    def reciprocal_rank_fusion(self, result_lists: List[List[RetrievalResult]], k: int = 60) -> List[RetrievalResult]:
        """RRF（Reciprocal Rank Fusion）算法融合多个结果列表"""
        
        rrf_scores: Dict[str, float] = defaultdict(float)
        id_to_result: Dict[str, RetrievalResult] = {}
        
        for result_list in result_lists:
            for rank, result in enumerate(result_list, 1):
                rrf_scores[result.id] += 1.0 / (k + rank)
                if result.id not in id_to_result:
                    id_to_result[result.id] = result
        
        # 创建融合结果
        fused_results = []
        for doc_id, score in rrf_scores.items():
            if doc_id in id_to_result:
                result = id_to_result[doc_id]
                result.score = score
                fused_results.append(result)
        
        # 按分数排序
        fused_results.sort(key=lambda x: x.score, reverse=True)
        return fused_results

    def retrieve_single_standard(self, standard: str, query: str, 
                                top_k_vector: int = 20, top_k_bm25: int = 30,
                                hybrid_alpha: float = 0.7) -> List[RetrievalResult]:
        """在单个标准体系内检索"""
        
        # 准备查询（可能需要翻译）
        standard_cfg = self.standards_cfg.get(standard, {})
        # 优先使用original_language，其次使用language
        target_lang = standard_cfg.get('original_language', standard_cfg.get('language', 'zh'))
        
        # 翻译查询（如果需要）
        translated_query = self.translation_service.translate_query(query, target_lang)
        
        logging.info(f"Retrieving from standard {standard} with query: '{translated_query}'")
        
        # 向量检索
        vector_results = []
        if self.embed_client:
            try:
                query_vec = self.get_embedding(query)  # 使用原始查询获取向量
                vector_results = self.vector_query_standard(standard, query_vec, top_k_vector)
            except Exception as e:
                logging.error(f"Vector retrieval failed for {standard}: {e}")
        
        # BM25检索（使用翻译后的查询）
        bm25_results = self.bm25_query_standard(standard, translated_query, top_k_bm25)
        
        # 混合融合
        if vector_results and bm25_results:
            return self.hybrid_fusion(vector_results, bm25_results, hybrid_alpha)
        elif vector_results:
            return vector_results[:top_k_vector]
        elif bm25_results:
            return bm25_results[:top_k_bm25]
        else:
            return []

    def retrieve_multi_standard(self, standards: List[str], query: str,
                               top_k_per_standard: int = 15,
                               final_top_k: int = 20) -> List[RetrievalResult]:
        """多标准检索和融合"""
        
        logging.info(f"Multi-standard retrieval from: {standards}")
        
        all_results = []
        
        # 对每个标准进行检索
        for standard in standards:
            if standard not in self.standards_cfg:
                logging.warning(f"Standard {standard} not found in configuration")
                continue
                
            if not self.standards_cfg[standard].get('enabled', True):
                logging.info(f"Standard {standard} is disabled, skipping")
                continue
            
            try:
                results = self.retrieve_single_standard(
                    standard, query, 
                    top_k_vector=top_k_per_standard,
                    top_k_bm25=top_k_per_standard * 2
                )
                all_results.append(results[:top_k_per_standard])
                logging.info(f"Retrieved {len(results)} results from standard {standard}")
                
            except Exception as e:
                logging.error(f"Retrieval failed for standard {standard}: {e}")
        
        if not all_results:
            return []
        
        # 使用RRF融合所有结果
        fused_results = self.reciprocal_rank_fusion(all_results)
        
        # 返回最终的top-k结果
        return fused_results[:final_top_k]

    def close(self):
        """关闭连接"""
        if hasattr(self, 'driver'):
            self.driver.close()
        if hasattr(self, 'embed_client') and self.embed_client:
            self.embed_client.close()
        if hasattr(self, 'translation_service'):
            self.translation_service.close()


def test_multi_standard_retrieval():
    """测试多标准检索"""
    import yaml
    
    # 加载配置
    with open('../config.yaml', 'r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
    
    retriever = MultiStandardRetriever(cfg)
    
    # 测试查询
    test_queries = [
        "汽车安全带标准要求",
        "电动汽车电池安全",
        "vehicle lighting regulations"
    ]
    
    for query in test_queries:
        print(f"查询: {query}")
        
        # 单标准检索测试
        results = retriever.retrieve_single_standard("GB", query, top_k_vector=5, top_k_bm25=5)
        print(f"GB标准检索结果: {len(results)} 条")
        for i, r in enumerate(results[:3]):
            print(f"  {i+1}. {r.title_path} (score: {r.score:.3f})")
        
        # 多标准检索测试（如果有多个标准）
        available_standards = [std for std, cfg in cfg.get('standards', {}).items() 
                             if cfg.get('enabled', True)]
        if len(available_standards) > 1:
            multi_results = retriever.retrieve_multi_standard(available_standards[:2], query)
            print(f"多标准检索结果: {len(multi_results)} 条")
            for i, r in enumerate(multi_results[:3]):
                print(f"  {i+1}. [{r.standard}] {r.title_path} (score: {r.score:.3f})")
        
        print("-" * 60)
    
    retriever.close()


if __name__ == '__main__':
    test_multi_standard_retrieval()
