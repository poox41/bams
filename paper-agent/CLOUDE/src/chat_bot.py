import argparse
import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Tuple, Generator, Optional

import httpx
import numpy as np
from neo4j import GraphDatabase
import yaml
import re
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

# 导入新的多标准模块
try:
    from query_intent_parser import QueryIntentParser
    from multi_standard_retrieval import MultiStandardRetriever, RetrievalResult
    from translation_service import TranslationService
    MULTI_STANDARD_ENABLED = True
except ImportError as e:
    logging.warning(f"Multi-standard modules not available: {e}")
    MULTI_STANDARD_ENABLED = False


@dataclass
class Retrieved:
    id: str
    score: float
    file: str
    title_path: str
    text: str
    chunk_type: str = "section"


def read_config(path: str) -> Dict[str, Any]:
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


@retry(
    stop=stop_after_attempt(3),  # 最多重试2次（总共3次尝试）
    wait=wait_exponential(multiplier=1, min=1, max=10),  # 指数退避：1s, 2s, 4s
    retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException, httpx.ConnectError))
)
def get_embedding(cfg: Dict[str, Any], text: str) -> List[float]:
    e = cfg['embeddings']
    headers = {}
    api_key = (e.get('api_key') or '').strip()
    if api_key:
        headers['Authorization'] = f"Bearer {api_key}"
    client = httpx.Client(base_url=e['base_url'].rstrip('/'), timeout=60, headers=headers)
    payload = {'model': e['model'], 'input': text}
    r = client.post('/embeddings', json=payload)
    r.raise_for_status()
    return r.json()['data'][0]['embedding']


def vector_query(cfg: Dict[str, Any], query_vec: List[float], top_k: int) -> List[Retrieved]:
    neo = cfg['neo4j']
    driver = GraphDatabase.driver(neo['uri'], auth=(neo['user'], neo['password']))
    database = neo.get('database')
    with driver.session(database=database) if database else driver.session() as s:
        try:
            res = s.run(
                "CALL db.index.vector.queryNodes('chunk_embedding_index', $k, $q) YIELD node, score "
                "RETURN node.id AS id, score, node.file AS file, node.title_path AS title_path, node.text AS text, node.chunk_type AS chunk_type",
                k=top_k,
                q=query_vec,
            )
            rows = [
                {
                    'id': r['id'],
                    'score': r['score'],
                    'file': r['file'],
                    'title_path': r['title_path'],
                    'text': r['text'],
                    'chunk_type': r.get('chunk_type', 'section'),
                }
                for r in res
            ]
        except Exception:
            with driver.session(database=database) if database else driver.session() as s2:
                res_all = s2.run("MATCH (c:Chunk) WHERE c.embedding IS NOT NULL RETURN c.id AS id, c.embedding AS emb, c.file AS file, c.title_path AS title_path, c.text AS text, c.chunk_type AS chunk_type")
                tmp_rows = []
                a = np.array(query_vec, dtype=float)
                an = np.linalg.norm(a) + 1e-9
                for r in res_all:
                    b = np.array(r['emb'], dtype=float)
                    sim = float(np.dot(a, b) / (an * (np.linalg.norm(b) + 1e-9)))
                    tmp_rows.append((r['id'], sim, r['file'], r['title_path'], r['text'], r.get('chunk_type', 'section')))
                tmp_rows.sort(key=lambda x: x[1], reverse=True)
                tmp_rows = tmp_rows[:top_k]
                rows = [
                    {
                        'id': t[0], 'score': t[1], 'file': t[2], 'title_path': t[3], 'text': t[4], 'chunk_type': t[5]
                    }
                    for t in tmp_rows
                ]
    driver.close()
    return [Retrieved(id=r['id'], score=r['score'], file=r['file'], title_path=r['title_path'], text=r['text'], chunk_type=r['chunk_type']) for r in rows]


def bm25_query(cfg: Dict[str, Any], query: str, limit: int) -> List[Retrieved]:
    neo = cfg['neo4j']
    driver = GraphDatabase.driver(neo['uri'], auth=(neo['user'], neo['password']))
    database = neo.get('database')
    def _run_fulltext() -> List[Dict[str, Any]]:
        with driver.session(database=database) if database else driver.session() as s:
            res = s.run(
                "CALL db.index.fulltext.queryNodes('chunk_fulltext', $q) YIELD node, score "
                "RETURN node.id AS id, score, node.file AS file, node.title_path AS title_path, node.text AS text, node.chunk_type AS chunk_type "
                "LIMIT $k",
                q=query, k=limit
            )
            return [
                {
                    'id': r['id'], 'score': r['score'], 'file': r['file'], 'title_path': r['title_path'], 'text': r['text'], 'chunk_type': r.get('chunk_type', 'section')
                }
                for r in res
            ]
    try:
        rows = _run_fulltext()
    except Exception:
        try:
            with driver.session(database=database) if database else driver.session() as s:
                s.run("CALL db.index.fulltext.createNodeIndex('chunk_fulltext', ['Chunk'], ['title_path','text'])")
            rows = _run_fulltext()
        except Exception:
            with driver.session(database=database) if database else driver.session() as s:
                res = s.run(
                    "MATCH (c:Chunk) WHERE c.text CONTAINS $q OR c.title_path CONTAINS $q "
                    "RETURN c.id AS id, c.file AS file, c.title_path AS title_path, c.text AS text, c.chunk_type AS chunk_type LIMIT $k",
                    q=query, k=limit
                )
                rows = [
                    {'id': r['id'], 'score': 0.0, 'file': r['file'], 'title_path': r['title_path'], 'text': r['text'], 'chunk_type': r.get('chunk_type', 'section')}
                    for r in res
                ]
    driver.close()
    return [Retrieved(id=r['id'], score=float(r.get('score', 0.0)), file=r['file'], title_path=r['title_path'], text=r['text'], chunk_type=r['chunk_type']) for r in rows]


def minmax_normalize(scores: Dict[str, float]) -> Dict[str, float]:
    if not scores:
        return {}
    vals = list(scores.values())
    lo, hi = min(vals), max(vals)
    rng = hi - lo + 1e-9
    return {k: (v - lo) / rng for k, v in scores.items()}


def extract_clause_id(title_path: str) -> str:
    if not title_path:
        return ""
    seg = title_path.split('>')[-1].strip()
    m = re.search(r'(附录\s*[A-Z]+(?:\.[0-9]+)*)', seg, flags=re.IGNORECASE)
    if m:
        return m.group(1).replace(' ', '')
    m = re.search(r'([0-9]+(?:\.[0-9]+)*)', seg)
    if m:
        return m.group(1)
    m = re.search(r'第\s*([一二三四五六七八九十百千0-9]+)\s*[章节]', seg)
    if m:
        return m.group(1)
    return seg


def extract_clause_full(d: Retrieved) -> str:
    text = d.text or ''
    if text:
        for raw_line in text.splitlines()[:5]:
            line = raw_line.strip()
            if not line:
                continue
            m = re.match(r'^(#{1,6}\s*)?((?:附录\s*[A-Z]+(?:\.[0-9]+)*)|(?:[0-9]+(?:\.[0-9]+)*))\s*([^#\n]{0,80})$', line)
            if m:
                num = (m.group(2) or '').strip()
                title = (m.group(3) or '').strip()
                label = num if not title else f"{num} {title}"
                return label.strip()
    leaf = (d.title_path or '').split('>')[-1].strip()
    return leaf or extract_clause_id(d.title_path or '')


def extract_charts_from_section_chunks(docs: List[Retrieved]) -> List[Retrieved]:
    """从正文chunk中提取图表信息，创建临时的图表chunk"""
    chart_chunks = []
    
    for doc in docs:
        if doc.chunk_type == 'section' and doc.text:
            # 查找图片和表格
            text = doc.text
            
            # 查找图片
            import re
            image_pattern = r'!\[([^\]]*)\]\(([^)]+)\)'
            images = re.findall(image_pattern, text)
            
            # 查找表格 - 改进正则表达式，确保匹配完整的表格
            table_pattern = r'(\|[^|\n]*\|(?:\n\|[^|\n]*\|)+)'
            tables = re.findall(table_pattern, text, re.MULTILINE)
            
            # 为每个图片创建临时图表chunk
            for i, (alt_text, url) in enumerate(images):
                # 查找图片前后的说明文字
                image_markdown = f"![{alt_text}]({url})"
                image_pos = text.find(image_markdown)
                
                # 提取图片前后的文本作为上下文
                context_before = ""
                context_after = ""
                
                if image_pos > 0:
                    # 向前查找，最多200字符
                    start = max(0, image_pos - 200)
                    context_before = text[start:image_pos].strip()
                
                if image_pos + len(image_markdown) < len(text):
                    # 向后查找，最多200字符
                    end = min(len(text), image_pos + len(image_markdown) + 200)
                    context_after = text[image_pos + len(image_markdown):end].strip()
                
                # 创建临时图表chunk
                chart_text = f"{context_before}\n\n{image_markdown}\n\n{context_after}".strip()
                
                # 尝试从上下文或alt_text中提取图片标题
                chart_title = f"图片 {i+1}"
                if alt_text and alt_text.strip():
                    chart_title = alt_text.strip()
                elif context_after:
                    # 从后续文字中提取可能的标题
                    lines = context_after.split('\n')
                    for line in lines[:3]:  # 只检查前3行
                        line = line.strip()
                        if line and ('图' in line or '表' in line or '曲线' in line or '图表' in line):
                            chart_title = line
                            break
                
                chart_chunk = Retrieved(
                    id=f"{doc.id}_chart_img_{i}",
                    score=doc.score,
                    file=doc.file,
                    title_path=f"{doc.title_path} > {chart_title}",
                    text=chart_text,
                    chunk_type="chart"
                )
                chart_chunks.append(chart_chunk)
            
            # 为每个表格创建临时图表chunk
            for i, table in enumerate(tables):
                # 查找表格前后的说明文字
                table_pos = text.find(table)
                
                context_before = ""
                context_after = ""
                
                if table_pos > 0:
                    # 向前查找，最多200字符
                    start = max(0, table_pos - 200)
                    context_before = text[start:table_pos].strip()
                
                if table_pos + len(table) < len(text):
                    # 向后查找，最多200字符
                    end = min(len(text), table_pos + len(table) + 200)
                    context_after = text[table_pos + len(table):end].strip()
                
                # 创建临时图表chunk
                chart_text = f"{context_before}\n\n{table}\n\n{context_after}".strip()
                
                # 尝试从上下文中提取表格标题
                chart_title = f"表格 {i+1}"
                if context_before:
                    # 从前面文字中提取可能的标题
                    lines = context_before.split('\n')
                    for line in reversed(lines[-3:]):  # 检查最后3行
                        line = line.strip()
                        if line and ('表' in line or 'Table' in line):
                            chart_title = line
                            break
                elif context_after:
                    # 从后续文字中提取可能的标题
                    lines = context_after.split('\n')
                    for line in lines[:3]:  # 只检查前3行
                        line = line.strip()
                        if line and ('表' in line or 'Table' in line):
                            chart_title = line
                            break
                
                chart_chunk = Retrieved(
                    id=f"{doc.id}_chart_table_{i}",
                    score=doc.score,
                    file=doc.file,
                    title_path=f"{doc.title_path} > {chart_title}",
                    text=chart_text,
                    chunk_type="chart"
                )
                chart_chunks.append(chart_chunk)
    
    return chart_chunks


def build_context(docs: List[Retrieved], max_chars: int) -> str:
    # 检查是否有专门的图表chunk
    has_chart_chunks = any(d.chunk_type == 'chart' for d in docs)
    
    # 如果没有图表chunk，从正文chunk中提取图表信息
    if not has_chart_chunks:
        section_chunks = [d for d in docs if d.chunk_type == 'section']
        if section_chunks:
            extracted_charts = extract_charts_from_section_chunks(section_chunks)
            if extracted_charts:
                # 将提取的图表chunk添加到文档列表前面，优先显示
                docs = extracted_charts + docs
                logging.info(f"Extracted {len(extracted_charts)} charts from section chunks")
    
    parts = []
    used = 0
    for d in docs:
        clause_label = extract_clause_full(d)
        if d.chunk_type == 'chart':
            # 图表chunk特殊处理
            header = f"[File] {d.file}\n[Chart] {clause_label}\n"
        else:
            header = f"[File] {d.file}\n[Clause] {clause_label}\n"
        body = (d.text or '')
        block = header + body + "\n\n"
        if used + len(block) > max_chars:
            break
        parts.append(block)
        used += len(block)
    return "".join(parts)


def sanitize_text_out(text: str) -> str:
    if not text:
        return text
    patterns = [
        (r"", ""),
        (r"<analysis>[\s\S]*?</analysis>", ""),
        (r"<reflection>[\s\S]*?</reflection>", ""),
    ]
    for pat, repl in patterns:
        text = re.sub(pat, repl, text, flags=re.IGNORECASE)
    text = re.sub(r"</?(think|analysis|reflection)[^>]*>", "", text, flags=re.IGNORECASE)
    return text


def format_answer_for_display(answer: str) -> str:
    """格式化答案以便在Gradio中更好地展示"""
    # 不需要额外的格式转换，Gradio会自动处理Markdown
    return answer


def strip_uncertain_if_nonempty(text: str) -> str:
    if not text:
        return text
    base = re.sub(r"\s*根据当前上下文无法确定[。.!！]?", "", text)
    
    # 应用格式化
    if base.strip():
        return format_answer_for_display(base)
    else:
        return format_answer_for_display(text)


def chat_messages(cfg: Dict[str, Any], question: str, context: str) -> List[Dict[str, str]]:
    system_prompt = cfg['chat'].get('system_prompt')
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": (
            "请基于以下上下文，为用户的问题提供准确、完整且有帮助的回答。\n\n"
            f"用户问题：{question}\n\n"
            "回答要求：\n"
            "1. **直接回答**：首先用1-2句话概括性地回答用户的核心问题\n\n"
            "2. **详细说明**：基于上下文内容，提供完整的解答：\n"
            "   - 将相关内容按逻辑关系组织，相邻或相关条款应合并说明\n"
            "   - **引用原文要求**：\n"
            "     * **特别重要**：对于非中文文档，必须提供关键条款的原文引用，不能仅用中文概括\n"
            "     * 原文引用格式：对于非中文文档，使用markdown引用格式 > 原文内容\n"
            "   - 如果引用的条款中提到了其他条款编号（如5.3、5.4等），要说明这些被引用条款的具体内容\n"
            "   - 在原文引用后，用自己的语言解释其含义和实际应用\n"
            "   - **重要**：如果上下文中包含图表（[Chart]标记的内容），请优先展示和解释这些图表，它们通常包含重要的视觉信息\n"
            "   - **重要**：如果上下文中沒有直接用[Chart]标记，但有图片或表格，请优先展示和解释这些图片或表格，它们通常包含重要的视觉信息。\n"
            "   - **重要**：当遇到![](URL)格式的图片链接时，例如![]()语法中如果没有直接描述，但紧邻了一个图x的标记，请把他们视为一体\n"
            "   - 每个要点末尾标注来源：*([文件] 文件名, [条款] 条款号)* 或 *([文件] 文件名, [图表] 图表描述)*\n\n"
            "3. **总结归纳**：最后简要总结关键要点，帮助用户理解\n\n"
            "4. **格式要求**：\n"
            "   - 使用 ### 标记主要章节标题\n"
            "   - 使用 **粗体** 突出关键概念\n"
            "   - 原文引用使用新段落，并用引号包围\n"
            "   - 解释说明另起段落\n\n"
            "5. **重要提示**：\n"
            "   - 绝对不要使用省略号（...）来省略原文内容\n"
            "   - 如果原文提到其他条款，必须解释被引用条款的内容\n"
            "   - 相邻条款（如4.1.2和4.1.3）应合并为一个逻辑单元说明\n"
            "   - 提供实质性的解释和理解，不仅仅是罗列条文\n\n"
            f"可用上下文：\n{context}\n"
        )}
    ]


@retry(
    stop=stop_after_attempt(3),  # 最多重试2次（总共3次尝试）
    wait=wait_exponential(multiplier=1, min=1, max=10),  # 指数退避：1s, 2s, 4s
    retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException, httpx.ConnectError))
)
def _llm_chat_request(cfg: Dict[str, Any], messages: List[Dict[str, str]], payload: Dict[str, Any]) -> str:
    """执行LLM聊天请求，带重试机制"""
    chat_cfg = cfg['chat']
    api_key = (chat_cfg.get('llm_api_key') or '').strip()
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f"Bearer {api_key}"
    client = httpx.Client(base_url=chat_cfg['llm_base_url'].rstrip('/'), timeout=120, headers=headers)
    r = client.post('/chat/completions', json=payload)
    r.raise_for_status()
    data = r.json()
    content = data['choices'][0].get('message', {}).get('content') or data['choices'][0].get('content')
    return content


def chat_answer(cfg: Dict[str, Any], question: str) -> str:
    """传统单标准聊天回答（向后兼容）"""
    chat = cfg['chat']
    top_k = int(chat.get('top_k', 6))
    top_k_dense = int(chat.get('top_k_dense', max(top_k, 12)))
    top_k_sparse = int(chat.get('top_k_sparse', max(top_k, 30)))
    hybrid_alpha = float(chat.get('hybrid_alpha', 0.7))
    hops = int(chat.get('neighbor_hops', 1))
    hard_ctx_cap = 30000
    max_ctx = min(int(chat.get('max_context_chars', 12000)), hard_ctx_cap)

    query_vec = get_embedding(cfg, question)

    dense = vector_query(cfg, query_vec, top_k_dense)
    sparse = bm25_query(cfg, question, top_k_sparse)
    dense_scores = {d.id: d.score for d in dense}
    sparse_scores = {s.id: s.score for s in sparse}
    dn = minmax_normalize(dense_scores)
    sn = minmax_normalize(sparse_scores)

    hybrid: Dict[str, float] = {}
    for cid in set(list(dn.keys()) + list(sn.keys())):
        hybrid[cid] = hybrid_alpha * dn.get(cid, 0.0) + (1 - hybrid_alpha) * sn.get(cid, 0.0)

    id_to_doc: Dict[str, Retrieved] = {}
    for d in dense:
        id_to_doc[d.id] = d
    for s in sparse:
        if s.id not in id_to_doc:
            id_to_doc[s.id] = s
    for cid, score in hybrid.items():
        if cid in id_to_doc:
            id_to_doc[cid].score = score

    base_ids = sorted(hybrid.keys(), key=lambda x: hybrid[x], reverse=True)[:top_k]
    neighbor_docs = expand_neighbors(cfg, query_vec, base_ids, hops, top_limit=top_k)
    for d in neighbor_docs:
        if d.id not in id_to_doc or d.score > id_to_doc[d.id].score:
            id_to_doc[d.id] = d

    merged_docs = list(id_to_doc.values())
    merged_docs.sort(key=lambda x: x.score, reverse=True)

    context = build_context(merged_docs, max_ctx)
    print("=" * 80)
    print("📋 检索到的上下文内容:")
    print("=" * 80)
    print(context)
    print("=" * 80)
    
    messages = chat_messages(cfg, question, context)
    print("🤖 LLM 输入消息:")
    print("=" * 80)
    for i, msg in enumerate(messages):
        print(f"消息 {i+1} ({msg['role']}):")
        print("-" * 40)
        print(msg['content'])
        print("-" * 40)
    print("=" * 80)
    
    payload = {
        'model': cfg['chat']['llm_model'],
        'messages': messages,
        'temperature': float(cfg['chat'].get('temperature', 0.2)),
    }
    print("📤 完整请求Payload:")
    print("=" * 80)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("=" * 80)
    
    content = _llm_chat_request(cfg, messages, payload)
    
    print("🤖 LLM 原始输出:")
    print("=" * 80)
    print(content)
    print("=" * 80)
    
    final_content = strip_uncertain_if_nonempty(sanitize_text_out(content))
    
    print("📝 最终处理后输出:")
    print("=" * 80)
    print(final_content)
    print("=" * 80)
    
    return final_content


def conversion_retrieved_to_retrieval_result(retrieved: Retrieved) -> RetrievalResult:
    """转换Retrieved对象到RetrievalResult对象"""
    return RetrievalResult(
        id=retrieved.id,
        score=retrieved.score,
        file=retrieved.file,
        title_path=retrieved.title_path,
        text=retrieved.text,
        chunk_type=retrieved.chunk_type,
        standard=getattr(retrieved, 'standard', ''),
        language=getattr(retrieved, 'language', ''),
        source_file=getattr(retrieved, 'source_file', '')
    )


def build_multi_standard_context(results: List[RetrievalResult], max_chars: int, standards_cfg: Dict[str, Any] = None) -> str:
    """构建多标准检索结果的上下文"""
    if not results:
        return ""
    
    parts = []
    current_chars = 0
    
    # 按标准分组
    by_standard = {}
    for result in results:
        standard = result.standard or "Unknown"
        if standard not in by_standard:
            by_standard[standard] = []
        by_standard[standard].append(result)
    
    # 为每个标准构建上下文
    for standard, standard_results in by_standard.items():
        if current_chars >= max_chars:
            break
            
        # 获取标准配置信息
        if standards_cfg and standard in standards_cfg:
            standard_cfg = standards_cfg[standard]
            description = standard_cfg.get('description', f'{standard}标准')
            language = standard_cfg.get('language', 'zh')
        else:
            description = f'{standard}标准'
            language = 'zh'
        
        # 根据语言决定引用格式
        if language != 'zh':
            # 非中文文档使用markdown引用格式
            header = f"\n## {description}\n"
        else:
            # 中文文档使用原有格式
            header = f"\n=== {description} ===\n"
        
        if current_chars + len(header) >= max_chars:
            break
        parts.append(header)
        current_chars += len(header)
        
        # 添加该标准的结果
        for result in standard_results:
            if current_chars >= max_chars:
                break
            
            # 根据语言决定引用格式
            if language != 'zh':
                # 非中文文档使用markdown引用格式
                section_text = f"\n> **{result.title_path}**\n> \n> {result.text}\n\n"
            else:
                # 中文文档使用原有格式
                section_text = f"\n【{result.title_path}】\n{result.text}\n"
            
            if current_chars + len(section_text) >= max_chars:
                remaining = max_chars - current_chars
                if remaining > 100:  # 至少保留100字符
                    truncated = section_text[:remaining] + "...\n"
                    parts.append(truncated)
                break
            
            parts.append(section_text)
            current_chars += len(section_text)
    
    return "".join(parts)


def multi_standard_chat_messages(cfg: Dict[str, Any], question: str, context: str, 
                                 intent_result: Dict[str, Any]) -> List[Dict[str, str]]:
    """多标准查询的消息构建"""
    standards = intent_result.get('target_standards', ['GB'])
    query_type = intent_result.get('query_type', 'single')
    
    system_prompt = cfg['chat'].get('system_prompt', '')
    
    # 获取标准配置信息
    standards_cfg = cfg.get('standards', {})
    
    # 根据查询类型调整系统提示
    if query_type == 'multi' and len(standards) > 1:
        standards_info = ', '.join(standards)
        system_addition = f"\n\n特别提示：本次查询涉及多个标准体系（{standards_info}），请在回答时明确区分不同标准的要求，并指出标准间的差异。"
        enhanced_system_prompt = system_prompt + system_addition
    else:
        enhanced_system_prompt = system_prompt
    
    return [
        {"role": "system", "content": enhanced_system_prompt},
        {"role": "user", "content": (
            "请基于以下上下文，为用户的问题提供准确、完整且有帮助的回答。\n\n"
            f"用户问题：{question}\n\n"
            "回答要求：\n"
            "1. **直接回答**：首先用1-2句话概括性地回答用户的核心问题\n\n"
            "2. **详细说明**：基于上下文内容，提供完整的解答：\n"
            "   - 将相关内容按逻辑关系组织，相邻或相关条款应合并说明\n"
            "   - **引用原文要求**：\n"
            "     * 引用原文时必须完整，不要使用省略号（...），即使原文较长也要完整引用\n"
            "     * **特别重要**：对于非中文文档，必须提供关键条款的原文引用，不能仅用中文概括\n"
            "     * 原文引用格式：对于非中文文档，使用markdown引用格式 > 原文内容\n"
            "     * 每个重要观点都必须有对应的原文支撑\n"
            "   - 如果涉及多个标准体系，请明确标注每个要求来自哪个标准\n"
            "   - 如果引用的条款中提到了其他条款编号（如5.3、5.4等），要说明这些被引用条款的具体内容\n"
            "   - 在原文引用后，用自己的语言解释其含义和实际应用\n"
            "   - **重要**：如果上下文中包含图表（[Chart]标记的内容），请优先展示和解释这些图表\n"
            "   - 每个要点末尾标注来源：*([标准] 标准名, [文件] 文件名, [条款] 条款号)*\n"
            "   - **重要**：对于非中文标准，如果标准名不明确，请使用文件名作为兜底标准名\n\n"
            "3. **标准对比**：如果涉及多个标准，请总结各标准间的主要差异\n\n"
            "4. **总结归纳**：最后简要总结关键要点，帮助用户理解\n\n"
            "5. **格式要求**：\n"
            "   - 使用 ### 标记主要章节标题\n"
            "   - 使用 **粗体** 突出关键概念\n"
            "   - 使用编号列表组织多个要点\n"
            f"\n上下文：\n{context}"
        )}
    ]


def chat_answer_agent(cfg: Dict[str, Any], question: str) -> str:
    """Agent模式的多标准聊天回答"""
    
    if not MULTI_STANDARD_ENABLED:
        logging.warning("Multi-standard mode not available, falling back to traditional mode")
        return chat_answer(cfg, question)
    
    print("🤖 启动Agent模式多标准查询")
    print("=" * 80)
    
    # 初始化组件
    intent_parser = QueryIntentParser(cfg)
    retriever = MultiStandardRetriever(cfg)
    
    try:
        # 1. 解析用户意图
        print("🔍 正在解析查询意图...")
        intent_result = intent_parser.parse_query_intent(question)
        print(f"意图解析结果: {json.dumps(intent_result, ensure_ascii=False, indent=2)}")
        
        target_standards = intent_result.get('target_standards', ['GB'])
        query_type = intent_result.get('query_type', 'single')
        confidence = intent_result.get('confidence', 0.0)
        
        print(f"目标标准: {target_standards}")
        print(f"查询类型: {query_type}")
        print(f"置信度: {confidence:.2f}")
        print("=" * 80)
        
        # 2. 执行检索
        chat = cfg['chat']
        top_k = int(chat.get('top_k', 10))
        max_ctx = min(int(chat.get('max_context_chars', 16000)), 30000)
        
        print("🔎 正在执行多标准检索...")
        
        if query_type == 'multi' and len(target_standards) > 1:
            # 多标准融合检索
            results = retriever.retrieve_multi_standard(
                target_standards, question, 
                top_k_per_standard=max(top_k // len(target_standards), 5),
                final_top_k=top_k
            )
            print(f"多标准融合检索完成，共获得 {len(results)} 条结果")
        else:
            # 单标准检索
            standard = target_standards[0]
            raw_results = retriever.retrieve_single_standard(
                standard, question,
                top_k_vector=top_k,
                top_k_bm25=top_k * 2
            )
            # 转换为RetrievalResult格式
            results = raw_results[:top_k]
            print(f"单标准检索完成（{standard}），共获得 {len(results)} 条结果")
        
        # 3. 构建上下文
        print("📝 正在构建上下文...")
        standards_cfg = cfg.get('standards', {})
        context = build_multi_standard_context(results, max_ctx, standards_cfg)
        print("上下文构建完成")
        print("=" * 80)
        print("📋 检索到的上下文内容:")
        print("=" * 80)
        print(context)
        print("=" * 80)
        
        # 4. 生成回答
        print("🤖 正在生成回答...")
        messages = multi_standard_chat_messages(cfg, question, context, intent_result)
        
        payload = {
            'model': cfg['chat']['llm_model'],
            'messages': messages,
            'temperature': float(cfg['chat'].get('temperature', 0.2)),
        }
        
        content = _llm_chat_request(cfg, messages, payload)
        final_content = strip_uncertain_if_nonempty(sanitize_text_out(content))
        
        print("🤖 LLM 原始输出:")
        print("=" * 80)
        print(content)
        print("=" * 80)
        
        print("📝 最终处理后输出:")
        print("=" * 80)
        print(final_content)
        print("=" * 80)
        
        return final_content
        
    except Exception as e:
        logging.error(f"Multi-standard chat failed: {e}")
        print(f"❌ Agent模式失败，回退到传统模式: {e}")
        return "### ⚠️ 系统繁忙\n\n抱歉，当前系统负载较高，请稍后重试。\n\n**建议操作：**\n- 请等待1-2分钟后重新提交问题\n- 尝试简化问题描述\n- 检查网络连接是否稳定\n\n如问题持续存在，请联系技术支持。"
    
    finally:
        # 清理资源
        intent_parser.close()
        retriever.close()


def chat_answer_agent_stream(cfg: Dict[str, Any], question: str) -> Generator[str, None, None]:
    """Agent模式的多标准聊天回答（流式版本）"""
    
    if not MULTI_STANDARD_ENABLED:
        logging.warning("Multi-standard mode not available, falling back to traditional mode")
        for chunk in chat_answer_stream(cfg, question):
            yield chunk
        return
    
    print("🤖 启动Agent模式多标准查询（流式）")
    print("=" * 80)
    
    # 初始化组件
    intent_parser = QueryIntentParser(cfg)
    retriever = MultiStandardRetriever(cfg)
    
    try:
        # 1. 解析用户意图
        print("🔍 正在解析查询意图...")
        intent_result = intent_parser.parse_query_intent(question)
        print(f"意图解析结果: {json.dumps(intent_result, ensure_ascii=False, indent=2)}")
        
        target_standards = intent_result.get('target_standards', ['GB'])
        query_type = intent_result.get('query_type', 'single')
        confidence = intent_result.get('confidence', 0.0)
        
        print(f"目标标准: {target_standards}")
        print(f"查询类型: {query_type}")
        print(f"置信度: {confidence:.2f}")
        print("=" * 80)
        
        # 2. 执行检索
        chat = cfg['chat']
        top_k = int(chat.get('top_k', 10))
        max_ctx = min(int(chat.get('max_context_chars', 16000)), 30000)
        
        print("🔎 正在执行多标准检索...")
        
        if query_type == 'multi' and len(target_standards) > 1:
            # 多标准融合检索
            results = retriever.retrieve_multi_standard(
                target_standards, question, 
                top_k_per_standard=max(top_k // len(target_standards), 5),
                final_top_k=top_k
            )
            print(f"多标准融合检索完成，共获得 {len(results)} 条结果")
        else:
            # 单标准检索
            standard = target_standards[0]
            raw_results = retriever.retrieve_single_standard(
                standard, question,
                top_k_vector=top_k,
                top_k_bm25=top_k * 2
            )
            # 转换为RetrievalResult格式
            results = raw_results[:top_k]
            print(f"单标准检索完成（{standard}），共获得 {len(results)} 条结果")
        
        # 3. 构建上下文
        print("📝 正在构建上下文...")
        standards_cfg = cfg.get('standards', {})
        context = build_multi_standard_context(results, max_ctx, standards_cfg)
        print("上下文构建完成")
        print("=" * 80)
        print("📋 检索到的上下文内容:")
        print("=" * 80)
        print(context)
        print("=" * 80)
        
        # 4. 生成回答（流式）
        print("🤖 正在生成回答（流式）...")
        messages = multi_standard_chat_messages(cfg, question, context, intent_result)
        
        payload = {
            'model': cfg['chat']['llm_model'],
            'messages': messages,
            'temperature': float(cfg['chat'].get('temperature', 0.2)),
        }
        
        print("🤖 LLM 流式输出 (实时):")
        print("=" * 80)
        
        collected_output = ""
        for chunk in _llm_stream_request(cfg, messages, payload):
            collected_output += chunk
            yield chunk
        
        print("=" * 80)
        print("📝 流式输出完成")
        print("=" * 80)
        
    except Exception as e:
        logging.error(f"Agent模式流式查询失败: {e}")
        yield "### ⚠️ 系统繁忙\n\n抱歉，当前系统负载较高，请稍后重试。\n\n**建议操作：**\n- 请等待1-2分钟后重新提交问题\n- 尝试简化问题描述\n- 检查网络连接是否稳定\n\n如问题持续存在，请联系技术支持。"
    finally:
        # 清理资源
        intent_parser.close()
        retriever.close()


@retry(
    stop=stop_after_attempt(3),  # 最多重试2次（总共3次尝试）
    wait=wait_exponential(multiplier=1, min=1, max=10),  # 指数退避：1s, 2s, 4s
    retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException, httpx.ConnectError))
)
def _llm_stream_request(cfg: Dict[str, Any], messages: List[Dict[str, str]], payload: Dict[str, Any]) -> Generator[str, None, None]:
    """执行LLM流式请求，带重试机制"""
    chat_cfg = cfg['chat']
    api_key = (chat_cfg.get('llm_api_key') or '').strip()
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f"Bearer {api_key}"
    
    # 添加stream参数
    payload['stream'] = True
    
    with httpx.Client(base_url=chat_cfg['llm_base_url'].rstrip('/'), timeout=None, headers=headers) as client:
        with client.stream('POST', '/chat/completions', json=payload) as resp:
            resp.raise_for_status()
            
            for line in resp.iter_lines():
                if not line:
                    continue
                if line.startswith('data: '):
                    data = line[6:]
                else:
                    data = line
                if data.strip() == "[DONE]":
                    break
                try:
                    data_obj = json.loads(data)
                    content = data_obj["choices"][0]["delta"].get("content")
                    if content:
                        yield content
                except json.JSONDecodeError:
                    pass
                except Exception:
                    pass


def get_all_paper_summaries(cfg: Dict[str, Any], standard: str = None) -> List[Dict[str, Any]]:
    """从文件系统读取所有论文摘要（只包含id、title、summary）"""
    # 直接使用chunks/lunwen和extra_chunks/lunwen目录（相对于项目根目录）
    # 如果当前在src目录，需要回到上一级目录
    current_dir = Path(__file__).parent
    if current_dir.name == 'src':
        base_dir = current_dir.parent
    else:
        base_dir = Path('.')
    
    chunks_dirs = [
        base_dir / 'chunks' / 'lunwen',
        base_dir / 'extra_chunks' / 'lunwen'
    ]
    
    papers = []
    # 读取所有目录下的JSONL文件
    for chunks_dir in chunks_dirs:
        logging.info(f"Loading papers from: {chunks_dir}")
        if not chunks_dir.exists():
            logging.debug(f"Chunks directory not found: {chunks_dir}")
            continue
        
        # 读取目录下所有JSONL文件
        for jsonl_file in sorted(chunks_dir.glob('*.jsonl')):
            try:
                with jsonl_file.open('r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        data = json.loads(line)
                        # 只处理type为summary的数据
                        if data.get('type') == 'summary':
                            papers.append({
                                'id': data.get('id', ''),
                                'title': data.get('title', ''),
                                'summary': data.get('summary', '')
                            })
            except Exception as e:
                logging.error(f"Error reading {jsonl_file}: {e}")
                continue
    
    # 按标题排序
    papers.sort(key=lambda x: x.get('title', ''))
    logging.info(f"Loaded {len(papers)} papers from chunks directories (chunks/lunwen and extra_chunks/lunwen)")
    return papers


def select_relevant_papers(cfg: Dict[str, Any], question: str, papers: List[Dict[str, Any]]) -> List[str]:
    """使用LLM从所有论文中选择最多3篇最相关的论文"""
    if not papers:
        return []
    
    # 构建论文列表文本（使用索引号而不是完整ID）
    papers_text = ""
    for i, paper in enumerate(papers, 1):
        papers_text += f"{i}. 标题: {paper['title']}\n   摘要: {paper['summary'][:500]}...\n\n"
    
    system_prompt = (
        "你是一个学术文献检索助手。用户会提供一个检索问题，以及一个论文列表（包含标题和摘要）。"
        "请仔细分析用户的问题，从论文列表中选择最多3篇最相关的论文。\n\n"
        "要求：\n"
        "1. 仔细阅读用户的问题，理解其检索意图\n"
        "2. **重要**：如果用户的问题与论文检索无关（例如：'你好'、'你是谁'、'今天天气怎么样'、'帮我写代码'等），"
        "或者问题过于宽泛无法匹配到具体论文（例如：'告诉我一些知识'、'随便给我一篇论文'等），"
        "请直接返回空列表，表示没有找到相关论文\n"
        "3. 分析每篇论文的标题和摘要，判断是否与问题相关\n"
        "4. 选择最多3篇最相关的论文（如果都不相关，可以少于3篇，甚至0篇）\n"
        "5. 如果确实没有找到相关论文，请明确说明\"没有找到相关论文\"\n"
        "6. 必须实事求是，不要强行选择不相关的论文\n\n"
        "输出格式：\n"
        "如果找到相关论文，请输出JSON格式，使用论文的序号（1, 2, 3...）：\n"
        '{"selected_indices": [1, 2, 3]}\n'
        "如果没找到相关论文（包括无关问题的情况），请输出：\n"
        '{"selected_indices": []}\n'
        "或者：\n"
        '{"message": "没有找到相关论文"}'
    )
    
    user_prompt = (
        f"用户问题：{question}\n\n"
        f"论文列表：\n{papers_text}\n"
        "请根据用户问题，从上述论文列表中选择最多3篇最相关的论文。"
        "返回论文的序号（1, 2, 3...），而不是标题或其他信息。"
        "如果都不相关，请返回空列表或说明没有找到相关论文。"
    )
    
    chat_cfg = cfg['chat']
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    payload = {
        'model': chat_cfg['llm_model'],
        'messages': messages,
        'temperature': 0.1,  # 降低温度以提高确定性
    }
    
    content = _llm_chat_request(cfg, messages, payload)
    logging.info(f"LLM选择论文的返回内容: {content}")
    
    # 解析返回的JSON
    try:
        # 尝试提取JSON
        import json
        json_match = re.search(r'\{[^}]+\}', content, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            if 'selected_indices' in result:
                indices = result['selected_indices']
                # 将索引号转换为实际的论文ID（索引从1开始）
                selected_ids = []
                for idx in indices:
                    if isinstance(idx, int) and 1 <= idx <= len(papers):
                        selected_ids.append(papers[idx - 1]['id'])
                    elif isinstance(idx, str):
                        # 尝试解析字符串形式的数字
                        try:
                            idx_int = int(idx)
                            if 1 <= idx_int <= len(papers):
                                selected_ids.append(papers[idx_int - 1]['id'])
                        except ValueError:
                            pass
                return selected_ids[:3]  # 最多返回3篇
            elif 'selected_papers' in result:
                # 兼容旧格式（直接返回ID）
                return result['selected_papers'][:3]
            elif 'message' in result and '没有找到' in result['message']:
                return []
    except Exception as e:
        logging.warning(f"解析LLM返回的JSON失败: {e}")
        pass
    
    # 如果解析失败，尝试从文本中提取序号
    selected_ids = []
    # 查找数字模式（1-9的数字，可能是序号）
    number_pattern = r'\b([1-9])\b'
    matches = re.findall(number_pattern, content)
    for match in matches:
        idx = int(match)
        if 1 <= idx <= len(papers) and papers[idx - 1]['id'] not in selected_ids:
            selected_ids.append(papers[idx - 1]['id'])
    
    return selected_ids[:3]  # 最多返回3篇


def get_paper_details(cfg: Dict[str, Any], paper_ids: List[str]) -> List[Dict[str, Any]]:
    """根据论文ID从文件系统获取完整的论文信息（包括original_text）"""
    if not paper_ids:
        return []
    
    # 确定要读取的目录（包括chunks和extra_chunks）
    current_dir = Path(__file__).parent
    if current_dir.name == 'src':
        base_dir = current_dir.parent
    else:
        base_dir = Path('.')
    
    chunks_dirs = [
        base_dir / 'chunks' / 'lunwen',
        base_dir / 'extra_chunks' / 'lunwen'
    ]
    
    logging.info(f"Loading paper details for IDs: {paper_ids}")
    
    # 创建ID集合以便快速查找
    paper_ids_set = set(paper_ids)
    papers = []
    
    # 读取所有目录下的JSONL文件
    for chunks_dir in chunks_dirs:
        if not chunks_dir.exists():
            logging.debug(f"Chunks directory not found: {chunks_dir}")
            continue
        
        # 读取目录下所有JSONL文件
        for jsonl_file in sorted(chunks_dir.glob('*.jsonl')):
            try:
                with jsonl_file.open('r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        data = json.loads(line)
                        # 只处理type为summary且ID匹配的数据
                        if data.get('type') == 'summary' and data.get('id') in paper_ids_set:
                            papers.append({
                                'id': data.get('id', ''),
                                'title': data.get('title', ''),
                                'authors': data.get('authors', ''),
                                'summary': data.get('summary', ''),
                                'original_text': data.get('original_text', ''),
                                'file': data.get('file', '')
                            })
            except Exception as e:
                logging.error(f"Error reading {jsonl_file}: {e}")
                continue
    
    logging.info(f"成功获取 {len(papers)} 篇论文的详细信息，请求数量: {len(paper_ids)}")
    if len(papers) < len(paper_ids):
        missing_count = len(paper_ids) - len(papers)
        missing_ids = paper_ids_set - {p['id'] for p in papers}
        logging.warning(f"部分论文未找到，缺失数量: {missing_count}, 缺失ID: {missing_ids}")
    
    return papers


def paper_retrieval_answer(cfg: Dict[str, Any], question: str, standard: str = None) -> str:
    """两阶段论文检索和回答"""
    # 第一阶段：获取所有论文摘要，让LLM选择最相关的3篇
    print("📚 第一阶段：获取所有论文摘要...")
    all_papers = get_all_paper_summaries(cfg, standard)
    
    if not all_papers:
        return "抱歉，数据库中目前没有论文，无法回答您的问题。"
    
    print("🤖 正在使用LLM选择最相关的论文...")
    selected_ids = select_relevant_papers(cfg, question, all_papers)
    
    if not selected_ids:
        return "抱歉，根据您的问题，我没有在数据库中找到相关的论文。请尝试换一种方式提问，或者检查问题是否与论文库的主题相关。"
    
    print("✅ 已选择相关论文")
    
    # 第二阶段：获取选中论文的完整信息
    print("📄 第二阶段：获取选中论文的完整信息...")
    selected_papers = get_paper_details(cfg, selected_ids)
    
    if not selected_papers:
        return "抱歉，获取论文详细信息时出错。"
    
    # 构建论文内容列表
    papers_content = ""
    for i, paper in enumerate(selected_papers, 1):
        papers_content += f"\n## 论文 {i}: {paper['title']}\n"
        papers_content += f"**作者**: {paper.get('authors', '未知')}\n\n"
        papers_content += f"**摘要**: {paper.get('summary', '')}\n\n"
        papers_content += f"**全文**:\n{paper.get('original_text', '')}\n\n"
        papers_content += "---\n"
    
    # 使用LLM回答问题
    print("🤖 正在基于选中的论文生成回答...")
    system_prompt = (
        "你是一个学术文献问答助手。用户会提供一个检索问题，以及我们查找到的相关论文内容（包括标题、作者、摘要和全文）。"
        "请仔细阅读这些论文内容，基于论文中的信息回答用户的问题。\n\n"
        "要求：\n"
        "1. 仔细阅读用户的问题，理解其意图\n"
        "2. 基于我们查找到的论文内容回答问题，优先引用论文中的具体信息\n"
        "3. 如果论文内容不足以回答问题，请明确说明\n"
        "4. 回答要准确、客观，基于论文内容，不要编造信息\n"
        "5. 可以引用论文的标题和关键内容来支持你的回答\n"
        "6. 回答时可以说\"根据我们查找到的论文\"或\"基于检索到的论文\"，而不是\"基于您提供的论文\"\n"
    )
    
    user_prompt = (
        f"用户问题：{question}\n\n"
        f"我们查找到的相关论文内容：\n{papers_content}\n\n"
        "请基于我们查找到的上述论文内容回答用户的问题。如果论文内容不足以回答问题，请明确说明。"
    )
    
    chat_cfg = cfg['chat']
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    payload = {
        'model': chat_cfg['llm_model'],
        'messages': messages,
        'temperature': float(chat_cfg.get('temperature', 0.2)),
    }
    
    content = _llm_chat_request(cfg, messages, payload)
    return content


def paper_retrieval_answer_stream(cfg: Dict[str, Any], question: str, standard: str = None) -> Generator[str, None, None]:
    """两阶段论文检索和回答（流式版本）"""
    # 第一阶段：检索论文
    yield "📚 正在检索论文...\n\n"
    try:
        all_papers = get_all_paper_summaries(cfg, standard)
        logging.info(f"Retrieved {len(all_papers)} papers from file system")
    except Exception as e:
        logging.error(f"Error retrieving papers: {e}", exc_info=True)
        yield f"抱歉，检索论文时出错：{str(e)}"
        return
    
    if not all_papers:
        yield "抱歉，数据库中目前没有论文，无法回答您的问题。"
        return
    
    yield "🔍 正在筛选相关论文...\n\n"
    selected_ids = select_relevant_papers(cfg, question, all_papers)
    
    if not selected_ids:
        yield "抱歉，根据您的问题，我没有在数据库中找到相关的论文。请尝试换一种方式提问，或者检查问题是否与论文库的主题相关。"
        return
    
    # 第一阶段结束，显示找到的论文列表（不显示数量）
    yield "✅ 找到以下相关论文：\n"
    for pid in selected_ids:
        # 找到对应的标题
        paper_title = next((p['title'] for p in all_papers if p['id'] == pid), "未知论文")
        yield f"- {paper_title}\n"
    yield "\n"
    
    # 第二阶段：详细分析
    yield "📊 正在详细分析...\n\n"
    selected_papers = get_paper_details(cfg, selected_ids)
    
    if not selected_papers:
        yield "抱歉，处理论文时遇到问题，请稍后重试。"
        return
    
    # 构建论文内容列表
    papers_content = ""
    for i, paper in enumerate(selected_papers, 1):
        papers_content += f"\n## 论文 {i}: {paper['title']}\n"
        papers_content += f"**作者**: {paper.get('authors', '未知')}\n\n"
        papers_content += f"**摘要**: {paper.get('summary', '')}\n\n"
        papers_content += f"**全文**:\n{paper.get('original_text', '')}\n\n"
        papers_content += "---\n"
    
    # 使用LLM回答问题（流式）
    yield "✍️ 正在生成回答...\n\n"
    yield "---\n\n"
    
    system_prompt = (
        "你是一个学术文献问答助手。用户会提供一个检索问题，以及我们查找到的相关论文内容（包括标题、作者、摘要和全文）。"
        "请仔细阅读这些论文内容，基于论文中的信息回答用户的问题。\n\n"
        "要求：\n"
        "1. 仔细阅读用户的问题，理解其意图\n"
        "2. 基于我们查找到的论文内容回答问题，优先引用论文中的具体信息\n"
        "3. 如果论文内容不足以回答问题，请明确说明\n"
        "4. 回答要准确、客观，基于论文内容，不要编造信息\n"
        "5. 可以引用论文的标题和关键内容来支持你的回答\n"
        "6. 回答时可以说\"根据我们查找到的论文\"或\"基于检索到的论文\"，而不是\"基于您提供的论文\"\n"
        "7. 用户的问题可能不明确，或者是检索类的，这时你根据用户的大致问题，从查找到的文献总结相关内容即可，不要出现由于‘用户未明确提出具体问题’,这样的表达\n"
    )
    
    user_prompt = (
        f"用户问题：{question}\n\n"
        f"我们查找到的相关论文（以下涉及多篇论文，所有的回答必须从这部分摘要，不得编造或引用其他来源的论文）内容：\n{papers_content}\n\n"
        "请基于我们查找到的上述论文内容回答用户的问题。"
        "用户的问题可能不明确，或者是检索类的，这时你根据用户的大致问题，从查找到的文献总结相关内容即可，不要帮用户编造问题"
        "不要出现由于‘用户未明确提出具体问题’,这样的表达。"
        "由于论文是我们自己检索的，不是用户提供的，因此需要说明根据检索到的论文回答。"
        "如果查找到多篇论文，每篇都要进行总结。"
        "每篇相关论文以论文标题，相关内容，研究总结三部分组成"
        "所有的文献必须基于我们查找到的相关论文输入的内容，不要编造或引用其他来源的论文"
    )
    
    chat_cfg = cfg['chat']
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    payload = {
        'model': chat_cfg['llm_model'],
        'messages': messages,
        'temperature': float(chat_cfg.get('temperature', 0.2)),
    }
    
    # 流式输出回答
    for chunk in _llm_stream_request(cfg, messages, payload):
        yield chunk


def chat_answer_stream(cfg: Dict[str, Any], question: str) -> Generator[str, None, None]:
    chat = cfg['chat']
    top_k = int(chat.get('top_k', 6))
    top_k_dense = int(chat.get('top_k_dense', max(top_k, 12)))
    top_k_sparse = int(chat.get('top_k_sparse', max(top_k, 30)))
    hybrid_alpha = float(chat.get('hybrid_alpha', 0.7))
    hops = int(chat.get('neighbor_hops', 1))
    hard_ctx_cap = 30000
    max_ctx = min(int(chat.get('max_context_chars', 12000)), hard_ctx_cap)

    query_vec = get_embedding(cfg, question)

    dense = vector_query(cfg, query_vec, top_k_dense)
    sparse = bm25_query(cfg, question, top_k_sparse)
    dense_scores = {d.id: d.score for d in dense}
    sparse_scores = {s.id: s.score for s in sparse}
    dn = minmax_normalize(dense_scores)
    sn = minmax_normalize(sparse_scores)

    hybrid: Dict[str, float] = {}
    for cid in set(list(dn.keys()) + list(sn.keys())):
        hybrid[cid] = hybrid_alpha * dn.get(cid, 0.0) + (1 - hybrid_alpha) * sn.get(cid, 0.0)

    id_to_doc: Dict[str, Retrieved] = {}
    for d in dense:
        id_to_doc[d.id] = d
    for s in sparse:
        if s.id not in id_to_doc:
            id_to_doc[s.id] = s
    for cid, score in hybrid.items():
        if cid in id_to_doc:
            id_to_doc[cid].score = score

    base_ids = sorted(hybrid.keys(), key=lambda x: hybrid[x], reverse=True)[:top_k]
    neighbor_docs = expand_neighbors(cfg, query_vec, base_ids, hops, top_limit=top_k)
    for d in neighbor_docs:
        if d.id not in id_to_doc or d.score > id_to_doc[d.id].score:
            id_to_doc[d.id] = d

    merged_docs = list(id_to_doc.values())
    merged_docs.sort(key=lambda x: x.score, reverse=True)

    context = build_context(merged_docs, max_ctx)
    print("=" * 80)
    print("📋 检索到的上下文内容 (流式):")
    print("=" * 80)
    print(context)
    print("=" * 80)
    
    messages = chat_messages(cfg, question, context)
    print("🤖 LLM 输入消息 (流式):")
    print("=" * 80)
    for i, msg in enumerate(messages):
        print(f"消息 {i+1} ({msg['role']}):")
        print("-" * 40)
        print(msg['content'])
        print("-" * 40)
    print("=" * 80)
    
    payload = {
        'model': cfg['chat']['llm_model'],
        'messages': messages,
        'temperature': float(cfg['chat'].get('temperature', 0.2)),
        'stream': True,
    }
    print("📤 完整请求Payload (流式):")
    print("=" * 80)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("=" * 80)
    yielded = False
    mute_tag: str = ''
    collected_output = ""  # 收集所有输出用于打印
    
    print("🤖 LLM 流式输出 (实时):")
    print("=" * 80)
    
    try:
        for piece in _llm_stream_request(cfg, messages, payload):
            chunk = piece
            if mute_tag:
                end_token = f"</{mute_tag}>"
                if end_token in chunk:
                    chunk = chunk.split(end_token, 1)[1]
                    mute_tag = ''
                else:
                    continue
            for t in ("think", "analysis", "reflection"):
                open_tok = f"<{t}"
                if open_tok in chunk:
                    pre = chunk.split(open_tok, 1)[0]
                    if pre:
                        # 同时移除"根据当前上下文无法确定"提示
                        pre = re.sub(r"根据当前上下文无法确定[。.!！]?", "", pre)
                        if pre.strip():
                            yielded = True
                            collected_output += pre
                            print(pre, end='', flush=True)  # 实时打印
                            yield pre
                    mute_tag = t
                    chunk = ''
                    break
            if chunk:
                # 同时移除"根据当前上下文无法确定"提示
                chunk = re.sub(r"根据当前上下文无法确定[。.!！]?", "", chunk)
                if chunk.strip():
                    yielded = True
                    collected_output += chunk
                    print(chunk, end='', flush=True)  # 实时打印
                    yield chunk
    except Exception:
        text = chat_answer(cfg, question)
        yielded = True
        collected_output = text
        print(text, end='', flush=True)  # 实时打印
        yield text
    
    print("\n" + "=" * 80)
    print("📝 流式输出完整内容:")
    print("=" * 80)
    print(collected_output)
    print("=" * 80)
    if not yielded:
        # 若最终没有任何输出，再返回无法确定提示
        yield "根据当前上下文无法确定"


def expand_neighbors(cfg: Dict[str, Any], query_vec: List[float], ids: List[str], hops: int, top_limit: int = 20) -> List[Retrieved]:
    if hops <= 0:
        return []
    neo = cfg['neo4j']
    driver = GraphDatabase.driver(neo['uri'], auth=(neo['user'], neo['password']))
    database = neo.get('database')
    out: List[Retrieved] = []
    with driver.session(database=database) if database else driver.session() as s:
        a = np.array(query_vec, dtype=float)
        an = np.linalg.norm(a) + 1e-9
        for cid in ids:
            if cid.endswith('__file'):
                res = s.run(
                    "MATCH (c:Chunk {id:$id})-[]->(n:Chunk) "
                    "WHERE n.embedding IS NOT NULL "
                    "RETURN n.id AS id, n.file AS file, n.title_path AS title_path, n.text AS text, n.embedding AS emb, n.chunk_type AS chunk_type",
                    id=cid,
                )
                scored: List[Tuple[str, float, str, str, str, str]] = []
                for r in res:
                    b = np.array(r['emb'], dtype=float)
                    sim = float(np.dot(a, b) / (an * (np.linalg.norm(b) + 1e-9)))
                    scored.append((r['id'], sim, r['file'], r['title_path'], r['text'], r.get('chunk_type', 'section')))
                scored.sort(key=lambda x: x[1], reverse=True)
                for sid, sim, f, tp, txt, ct in scored[:top_limit]:
                    out.append(Retrieved(id=sid, score=sim, file=f, title_path=tp, text=txt, chunk_type=ct))
            else:
                cypher = (
                    "MATCH (c:Chunk {id:$id}) "
                    f"CALL {{ WITH c MATCH (c)-[r*1..{int(hops)}]->(n:Chunk) RETURN n LIMIT $limit }} "
                    "RETURN DISTINCT n.id AS id, n.file AS file, n.title_path AS title_path, n.text AS text, n.chunk_type AS chunk_type LIMIT $limit"
                )
                res = s.run(cypher, id=cid, limit=top_limit)
                for r in res:
                    out.append(Retrieved(id=r['id'], score=0.0, file=r['file'], title_path=r['title_path'], text=r['text'], chunk_type=r.get('chunk_type', 'section')))
    driver.close()
    return out


def main():
    ap = argparse.ArgumentParser(description='基于 Neo4j + 向量检索 的对话机器人（支持多标准Agent模式）')
    ap.add_argument('-c', '--config', default='../config.yaml')
    ap.add_argument('-q', '--question', required=True)
    ap.add_argument('--stream', action='store_true', help='使用流式输出')
    ap.add_argument('--agent', action='store_true', help='启用Agent模式（多标准智能查询）')
    ap.add_argument('--traditional', action='store_true', help='强制使用传统单标准模式')
    args = ap.parse_args()

    cfg = read_config(args.config)
    
    # 确定使用的模式
    if args.traditional:
        mode = 'traditional'
    elif args.agent:
        mode = 'agent'
    else:
        # 自动检测：如果配置了多个标准体系，默认使用agent模式
        standards_cfg = cfg.get('standards', {})
        enabled_standards = [std for std, std_cfg in standards_cfg.items() 
                           if std_cfg.get('enabled', True)]
        mode = 'agent' if len(enabled_standards) > 1 and MULTI_STANDARD_ENABLED else 'traditional'
    
    print(f"🔧 运行模式: {mode}")
    
    if args.stream:
        if mode == 'agent':
            print("⚠️  Agent模式暂不支持流式输出，自动切换到普通输出")
            ans = chat_answer_agent(cfg, args.question)
            print(ans)
        else:
            for chunk in chat_answer_stream(cfg, args.question):
                print(chunk, end='', flush=True)
            print()
    else:
        if mode == 'agent':
            ans = chat_answer_agent(cfg, args.question)
        else:
            ans = chat_answer(cfg, args.question)
        print(ans)


if __name__ == '__main__':
    main()