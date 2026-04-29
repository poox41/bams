import argparse
import json
from pathlib import Path
from typing import Dict, Any, Iterable, List

import httpx
import numpy as np
from neo4j import GraphDatabase, Driver
import yaml


def read_config(path: str) -> Dict[str, Any]:
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def yield_jsonl(path: Path) -> Iterable[Dict[str, Any]]:
    with path.open('r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def ensure_constraints(driver: Driver):
    cypher = [
        "CREATE CONSTRAINT summary_id IF NOT EXISTS FOR (s:Summary) REQUIRE s.id IS UNIQUE",
    ]
    with driver.session() as s:
        for c in cypher:
            s.execute_write(lambda tx, q: tx.run(q), c)
    
    # 注意：向量索引将在生成embeddings时动态创建，以自动获取正确的维度
    # 全文索引（BM25/Lucene）- 包含原始文本以便全文检索
    try:
        with driver.session() as s:
            s.run("CALL db.index.fulltext.createNodeIndex('summary_fulltext', ['Summary'], ['title','authors','summary','original_text'])")
    except Exception:
        # 已存在或不支持过程，忽略
        pass


def clear_database(driver: Driver, database: str | None):
    with driver.session(database=database) if database else driver.session() as s:
        s.execute_write(lambda tx: tx.run("MATCH (n) DETACH DELETE n"))




def upsert_summary(tx, summary: Dict[str, Any], standard: str = None):
    # 根据标准体系确定节点标签
    if standard:
        label = f"{standard}_Summary"
    else:
        label = "Summary"
    
    tx.run(
        f"MERGE (s:{label} {{id: $id}}) "
        "SET s.file=$file, s.title=$title, s.authors=$authors, s.summary=$summary, s.original_text=$original_text, s.standard=$standard, s.language=$language, s.source_file=$source_file",
        id=summary['id'],
        file=summary.get('file'),
        title=summary.get('title', ''),
        authors=summary.get('authors', ''),
        summary=summary.get('summary', ''),
        original_text=summary.get('original_text', ''),
        standard=summary.get('standard', standard),
        language=summary.get('language'),
        source_file=summary.get('source_file'),
    )


def load_summaries_dir(summary_dir: Path) -> List[Dict[str, Any]]:
    summaries: List[Dict[str, Any]] = []
    for p in sorted(summary_dir.glob('*.jsonl')):
        for rec in yield_jsonl(p):
            if (rec.get('type') or '').lower() == 'summary':
                summaries.append(rec)
    return summaries


def create_standard_indexes(driver: Driver, database: str | None, standard: str, standard_cfg: Dict[str, Any]):
    """为特定标准体系创建索引（仅创建全文索引，向量索引在生成embeddings时动态创建）"""
    label = f"{standard}_Summary"
    fulltext_index = standard_cfg['fulltext_index']
    
    with driver.session(database=database) if database else driver.session() as s:
        try:
            # 创建全文索引（包含原始文本）
            s.run(f"""
                CREATE FULLTEXT INDEX {fulltext_index} IF NOT EXISTS
                FOR (s:{label}) ON EACH [s.title, s.authors, s.summary, s.original_text]
            """)
            print(f"Created fulltext index: {fulltext_index}")
        except Exception as e:
            print(f"Fulltext index {fulltext_index} creation failed (may already exist): {e}")


def create_vector_index_with_sample(driver: Driver, database: str | None, standard: str, 
                                   standard_cfg: Dict[str, Any], embed_cfg: Dict[str, Any]):
    """通过生成示例embedding动态获取维度并创建向量索引"""
    
    label = f"{standard}_Summary"
    vector_index = standard_cfg['vector_collection']
    
    # 生成示例embedding获取维度
    try:
        import httpx
        client = httpx.Client(
            base_url=embed_cfg['base_url'].rstrip('/'), 
            timeout=120, 
            headers={'Authorization': f'Bearer {embed_cfg["api_key"]}'}
        )
        
        # 使用简单文本生成示例embedding
        payload = {
            'model': embed_cfg['model'],
            'input': ['sample text for dimension detection'],
        }
        response = client.post('/embeddings', json=payload)
        response.raise_for_status()
        
        sample_embedding = response.json()['data'][0]['embedding']
        dimensions = len(sample_embedding)
        
        print(f"Detected embedding dimensions: {dimensions} for model {embed_cfg['model']}")
        
        # 创建向量索引
        with driver.session(database=database) if database else driver.session() as s:
            s.run(f"""
                CREATE VECTOR INDEX {vector_index} IF NOT EXISTS
                FOR (s:{label}) ON (s.embedding)
                OPTIONS {{
                  indexConfig: {{
                    `vector.dimensions`: {dimensions},
                    `vector.similarity_function`: 'cosine'
                  }}
                }}
            """)
            print(f"Created vector index: {vector_index} (auto-detected dimensions: {dimensions})")
        
        client.close()
        return dimensions
        
    except Exception as e:
        print(f"Failed to create vector index with auto-detected dimensions: {e}")
        print("Vector index will be created when first embedding is inserted")
        return None


def ingest_standard(cfg: Dict[str, Any], standard: str, standard_cfg: Dict[str, Any], driver: Driver):
    """导入单个标准体系的数据"""
    neo = cfg['neo4j']
    database = neo.get('database')
    batch_size = int(neo.get('batch_size', 1000))

    summary_dir = Path(cfg['chunk']['out_dir']) / standard

    if not summary_dir.exists():
        print(f"Warning: Summary directory not found for standard {standard}: {summary_dir}")
        return 0

    summaries = load_summaries_dir(summary_dir)

    def write_summaries(batch):
        with driver.session(database=database) if database else driver.session() as session:
            session.execute_write(lambda tx: [upsert_summary(tx, summary, standard) for summary in batch])

    print(f"Standard {standard}: Preparing to write summaries={len(summaries)}")
    
    # 写入summaries
    for i in range(0, len(summaries), batch_size):
        write_summaries(summaries[i:i+batch_size])

    # 创建索引（仅全文索引，向量索引在生成embeddings时创建）
    create_standard_indexes(driver, database, standard, standard_cfg)
    
    return len(summaries)


def ingest_embeddings_for_standard(cfg: Dict[str, Any], standard: str, standard_cfg: Dict[str, Any], driver: Driver):
    """为特定标准体系生成嵌入向量"""
    if 'embeddings' not in cfg:
        return

    embed_cfg = cfg['embeddings']
    model = embed_cfg['model']
    base_url = embed_cfg['base_url'].rstrip('/')
    api_key = embed_cfg['api_key']
    max_chars = int(embed_cfg.get('max_chars', 8000))
    neo = cfg['neo4j']
    database = neo.get('database')
    label = f"{standard}_Summary"

    # 先动态创建向量索引（通过生成示例embedding获取维度）
    print(f"Creating vector index for standard {standard}...")
    create_vector_index_with_sample(driver, database, standard, standard_cfg, embed_cfg)

    def truncate_text(text: str) -> str:
        if text and len(text) > max_chars:
            return text[:max_chars]
        return text or ''

    client = httpx.Client(base_url=base_url, timeout=120, headers={'Authorization': f'Bearer {api_key}'})

    def compose_embedding_text(file: str | None, title: str | None, authors: str | None, summary: str | None) -> str:
        """组合标题、作者和摘要用于生成embedding"""
        file_part = file or ''
        title_part = title or ''
        authors_part = authors or ''
        summary_part = truncate_text(summary or '')
        return f"File: {file_part}\nTitle: {title_part}\nAuthors: {authors_part}\nSummary: {summary_part}"

    def embed_texts(texts: List[str]) -> List[List[float]]:
        payload = {
            'model': model,
            'input': texts,
        }
        r = client.post('/embeddings', json=payload)
        r.raise_for_status()
        data = r.json()
        vectors = [item['embedding'] for item in data['data']]
        return vectors

    with driver.session(database=database) if database else driver.session() as s:
        res = s.run(f"MATCH (s:{label}) RETURN s.id AS id, s.file AS file, s.title AS title, s.authors AS authors, s.summary AS summary")
        id_text = [(r['id'], compose_embedding_text(r['file'], r['title'], r['authors'], r['summary'])) for r in res]

    if not id_text:
        print(f"No summaries found for embedding in standard {standard}")
        return

    def write_embeddings(batch_ids: List[str], batch_vecs: List[List[float]]):
        with driver.session(database=database) if database else driver.session() as s:
            s.execute_write(
                lambda tx: [
                    tx.run(f"MATCH (s:{label} {{id:$id}}) SET s.embedding=$emb", id=i, emb=v)
                    for i, v in zip(batch_ids, batch_vecs)
                ]
            )

    bs = 64
    for i in range(0, len(id_text), bs):
        batch = id_text[i:i+bs]
        ids = [item[0] for item in batch]
        texts = [item[1] for item in batch]
        
        vecs = embed_texts(texts)
        write_embeddings(ids, vecs)

    print(f"Standard {standard}: Generated embeddings for {len(id_text)} summaries")


def ingest(cfg: Dict[str, Any]):
    neo = cfg['neo4j']
    uri = neo['uri']
    user = neo['user']
    password = neo['password']
    database = neo.get('database')
    global_override = bool(neo.get('override', False))

    driver = GraphDatabase.driver(uri, auth=(user, password))

    # 全局覆盖：清空整个数据库
    if global_override:
        print("Global override enabled, clearing entire database...")
        clear_database(driver, database)
    
    # 创建基础约束（向量索引将在embeddings生成时动态创建）
    ensure_constraints(driver)

    # 获取标准体系配置
    standards_cfg = cfg.get('standards', {})
    if not standards_cfg:
        print("No standards configuration found")
        driver.close()
        return

    total_summaries = 0

    # 处理每个启用的标准体系
    for standard, standard_cfg in standards_cfg.items():
        if not standard_cfg.get('enabled', True):
            print(f"Skipping disabled standard: {standard}")
            continue
            
        print(f"Processing standard: {standard} ({standard_cfg.get('description', '')})")
        
        summaries_count = ingest_standard(cfg, standard, standard_cfg, driver)
        total_summaries += summaries_count
        
        # 生成嵌入向量
        if 'embeddings' in cfg:
            ingest_embeddings_for_standard(cfg, standard, standard_cfg, driver)

    print(f"Ingest completed: {total_summaries} total summaries")

    driver.close()


def main():
    ap = argparse.ArgumentParser(description='导入论文摘要到 Neo4j')
    ap.add_argument('-c', '--config', default='../config.yaml')
    ap.add_argument('--override', action='store_true', help='导入前清空整个数据库')
    args = ap.parse_args()

    cfg = read_config(args.config)
    
    # 设置neo4j全局覆盖
    if args.override:
        cfg.setdefault('neo4j', {})['override'] = True
    
    ingest(cfg)
    print('Ingest completed.')


if __name__ == '__main__':
    main()


