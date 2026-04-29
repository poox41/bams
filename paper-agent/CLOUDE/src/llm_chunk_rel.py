import argparse
import json
import logging
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed

import httpx
import yaml


@dataclass
class Chunk:
    id: str
    file: str
    title_path: str
    text: str
    chunk_type: str = "section"  # "section" 或 "chart"


@dataclass
class Relation:
    source_id: str
    target_id: str
    type: str
    evidence: str


SYSTEM_PROMPT = (
    "你是一名学术文献分析专家。给定一篇学术论文的 Markdown 文本，请生成该论文的检索摘要。\n\n"
    "任务要求：\n"
    "1. 从论文中提取格式化的标题（去除Markdown标记，保留完整标题）\n"
    "2. 提取作者信息（包括所有作者姓名和所属机构）\n"
    "3. 生成检索摘要：这是一个用于后续检索时判断论文相关性的摘要，需要包含：\n"
    "   **主题层面**：\n"
    "   - 论文的核心研究问题和方法\n"
    "   - 主要贡献和创新点\n"
    "   - 应用领域和场景\n\n"
    "   **技术细节层面**（重要：用于匹配具体技术查询）：\n"
    "   - 关键技术、算法或框架的名称和描述\n"
    "   - 使用的数据集、实验设置、参数配置等具体信息\n"
    "   - 重要的实验结果、性能指标、数值结果\n"
    "   - 具体的技术实现细节、架构设计、流程步骤\n"
    "   - 涉及的具体工具、平台、库、框架名称\n"
    "   - 论文中提到的具体方法、技术、概念的详细描述\n\n"
    "   **关键词层面**：\n"
    "   - 关键词和术语（包括专业术语、技术名词、方法名称等）\n"
    "   - 便于检索匹配的各种表达方式\n\n"
    "4. 为每个自然段生成简要：\n"
    "   - 将论文正文按自然段拆分（每个自然段通常是一个完整的句子或几句话）\n"
    "   - 为每个有意义的自然段生成一个简要（10-50字）\n"
    "   - 简要应该概括该段落的核心内容，保留关键信息\n"
    "   - 跳过标题、作者信息、目录等非正文段落\n"
    "   - 跳过空段落或仅包含格式标记的段落\n"
    "   - 段落简要应该能够帮助检索时匹配到具体的段落内容\n\n"
    "   摘要应该足够详细和具体，既要包含主题概括，也要包含技术细节，"
    "使得用户在提问时（无论是主题性问题还是具体技术细节问题）都能够准确判断该论文是否相关。\n\n"
    "输出要求：\n"
    "- 严格输出JSON格式（UTF-8编码，无Markdown代码块、无注释）\n"
    "- 包含以下字段：\n"
    "  {\n"
    "    \"title\": \"论文标题（字符串）\",\n"
    "    \"authors\": \"作者信息（字符串，包含所有作者和机构）\",\n"
    "    \"summary\": \"检索摘要（字符串，包含主题层面、技术细节层面、关键词层面的内容）\",\n"
    "    \"paragraph_summaries\": [\n"
    "      \"段落1的简要（字符串）\",\n"
    "      \"段落2的简要（字符串）\",\n"
    "      ...\n"
    "    ]\n"
    "  }\n"
    "- paragraph_summaries 是一个字符串数组，按顺序对应论文中的各个自然段\n"
)

CHART_EXTRACTION_PROMPT = (
    "你是一名技术文档分析专家。请从给定的 Markdown 文本中提取所有图片和表格，为每个图片和表格创建独立的chunk。\n\n"
    "提取要求：\n"
    "1. 识别所有图片（![](url) 格式）和表格（| 格式）\n"
    "2. 为每个图片/表格创建独立的chunk\n"
    "3. 图片chunk的title_path格式：'章节名 > 图片描述'（如：'4.1 一般要求 > 图1 警告标签样式和内容'）\n"
    "4. 表格chunk的title_path格式：'章节名 > 表格描述'（如：'4.1 一般要求 > 表2 一般条件'）\n"
    "5. 如果没有明确的图片/表格标题，请根据内容总结一个描述性的标题\n"
    "6. text字段包含完整的图片/表格Markdown代码及其说明文字\n"
    "7. 保留图片URL和表格的完整结构\n"
    "8. **重要**：在text字段中，除了原始Markdown代码外，还要添加丰富的描述性文本，包括：\n"
    "   - 图片/表格的用途和功能描述\n"
    "   - 相关的技术术语和关键词\n"
    "   - 上下文中的相关说明文字\n"
    "   - 图片前后的说明文字（如'图 1 扫频振动加速度与频率关系曲线显然时一个图表'）\n"
    "   - 表格的列标题和数据类型信息\n"
    "   - 图表中涉及的技术参数和单位\n\n"
    "输出要求：\n"
    "- 严格输出JSON格式（UTF-8编码，无Markdown代码块、无注释）\n"
    "- 只包含一个字段：chunks（数组）\n"
    "- 每个chunk包含：{id: string, title_path: string, text: string, chunk_type: string}\n"
    "- id格式：chart_1, chart_2, ...\n"
    "- chunk_type：固定为'chart'\n"
)


def read_config(path: str) -> Dict[str, Any]:
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_markdowns(input_dir: str, includes: List[str]) -> Dict[str, str]:
    files: Dict[str, str] = {}
    for name in includes:
        p = Path(input_dir) / name
        if not p.exists():
            continue
        files[name] = p.read_text(encoding='utf-8')
    return files


def ensure_out_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def build_user_prompt(md_text: str, cfg: Dict[str, Any]) -> str:
    return (
        f"请分析以下学术论文的 Markdown 文本，生成检索摘要：\n\n"
        f"<markdown>\n{md_text}\n</markdown>\n\n"
        f"请仔细阅读全文，提取标题、作者信息，并生成详细的检索摘要。\n\n"
        f"**重要要求**：\n"
        f"1. 检索摘要（summary字段）应该包含：\n"
        f"   - 主题层面：核心研究问题、主要贡献、应用领域\n"
        f"   - 技术细节层面：关键技术、算法、数据集、实验设置、性能指标、实现细节等\n"
        f"   - 关键词层面：专业术语、技术名词、方法名称等\n"
        f"2. 为每个自然段生成简要（paragraph_summaries字段）：\n"
        f"   - 将论文正文按自然段拆分（每个自然段通常是一个完整的句子或几句话）\n"
        f"   - 为每个有意义的自然段生成一个简要（10-50字）\n"
        f"   - 简要应该概括该段落的核心内容，保留关键信息\n"
        f"   - 跳过标题、作者信息、目录等非正文段落\n"
        f"   - 跳过空段落或仅包含格式标记的段落\n"
        f"   - 段落简要应该能够帮助检索时匹配到具体的段落内容\n"
        f"3. 确保摘要能够匹配用户可能提出的各种问题，包括：\n"
        f"   - 主题性问题（如\"这篇论文研究什么\"）\n"
        f"   - 技术细节问题（如\"使用了什么数据集\"、\"性能如何\"、\"具体方法是什么\"）\n"
        f"   - 具体概念问题（如\"论文中提到的XX方法是什么\"）\n"
        f"   - 段落细节问题（如\"论文中关于XX的段落说了什么\"）\n\n"
        f"请确保输出格式为JSON，包含 title、authors、summary、paragraph_summaries 四个字段。\n"
        f"summary字段应该是一个连贯的文本，自然地融合主题概括、技术细节和关键词。\n"
        f"paragraph_summaries字段应该是一个字符串数组，按顺序对应论文中的各个自然段。\n"
    )


class OpenAICompatibleClient:
    def __init__(self, base_url: str, api_key: str, timeout: int = 120):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.timeout = timeout
        self.client = httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout,
            headers={
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json',
            },
        )
        self.chat = self._Chat(self)

    class _Completions:
        def __init__(self, outer: 'OpenAICompatibleClient'):
            self._outer = outer

        def create(self, *, model: str, messages: List[Dict[str, str]], temperature: float = None) -> str:
            payload = {
                'model': model,
                'messages': messages,
            }
            if temperature is not None:
                payload['temperature'] = temperature

            logging.info(f"POST {self._outer.base_url}/chat/completions model={model}")
            resp = self._outer.client.post('/chat/completions', json=payload)
            resp.raise_for_status()
            data = resp.json()
            choices = data.get('choices')
            if not choices:
                if 'error' in data:
                    logging.error(f"LLM error: {data['error']}")
                    raise RuntimeError(f"LLM error: {data['error']}")
                raise RuntimeError(f"Invalid response schema: missing 'choices'. Keys: {list(data.keys())}")
            first = choices[0]
            content = None
            if isinstance(first, dict):
                msg = first.get('message') or {}
                content = (
                    msg.get('content')
                    or first.get('content')
                    or first.get('text')
                    or (first.get('delta') or {}).get('content')
                )
            if not content:
                logging.error(f"Cannot extract content from response. choice keys: {list(first.keys())}")
                raise RuntimeError(f"Cannot extract content from response. choice keys: {list(first.keys())}")
            logging.info(f"LLM response length={len(content)}")
            return content

    class _Chat:
        def __init__(self, outer: 'OpenAICompatibleClient'):
            self.completions = OpenAICompatibleClient._Completions(outer)


def repair_json_via_llm(raw_content: str, cfg: Dict[str, Any]) -> Dict[str, Any]:
    """使用LLM修复JSON格式"""
    llm_cfg = cfg['llm']
    client = OpenAICompatibleClient(llm_cfg['base_url'], llm_cfg['api_key'], llm_cfg.get('request_timeout', 120))
    model = llm_cfg['model']
    sys = (
        "你是 JSON 修复器。任务：\n"
        "- 从用户提供的文本中提取或修复一个'有效且可被 json.loads 解析'的 JSON 对象；\n"
        "- 只能输出 JSON 本体，禁止任何解释或多余文本；\n"
        "- 目标结构：{\"title\": \"...\", \"authors\": \"...\", \"summary\": \"...\", \"paragraph_summaries\": [...]}；\n"
        "- paragraph_summaries 应该是一个字符串数组，如果无法提取，请输出空数组 []；\n"
        "- 如果无法提取，请输出 {\"title\": \"\", \"authors\": \"\", \"summary\": \"\", \"paragraph_summaries\": []}。"
    )
    user = f"原始内容如下，请修复为有效 JSON：\n<raw>\n{raw_content}\n</raw>"
    content = client.chat.completions.create(model=model, messages=[{"role": "system", "content": sys}, {"role": "user", "content": user}])
    logging.info(f"LLM JSON repair response length={len(content)}")
    
    # 打印JSON修复时的LLM输出
    print("\n" + "="*80)
    print("LLM JSON修复输出")
    print("="*80)
    print(content)
    print("="*80 + "\n")
    
    return json.loads(content)


def parse_llm_json_or_fallback(content: str, cfg: Dict[str, Any], file_stem: str) -> Dict[str, Any]:
    """解析LLM返回的JSON，支持多种格式提取"""
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        logging.warning("Primary JSON parse failed; trying fenced code extraction.")
        fenced = re.findall(r"```json\s*(.*?)```", content, flags=re.S | re.I)
        candidate = None
        if fenced:
            candidate = fenced[0]
        else:
            any_fenced = re.findall(r"```\s*(.*?)```", content, flags=re.S)
            if any_fenced:
                candidate = any_fenced[0]
        if not candidate:
            start = content.find('{')
            end = content.rfind('}')
            if start != -1 and end != -1 and end > start:
                candidate = content[start:end+1]
        if not candidate:
            raw_path = Path(cfg['io']['output_dir']) / f"raw_{file_stem}.txt"
            raw_path.write_text(content, encoding='utf-8')
            logging.error(f"Failed to extract JSON. Raw response saved to {raw_path}")
            # 尝试 LLM 修复
            try:
                return repair_json_via_llm(content, cfg)
            except Exception as e:
                logging.error(f"LLM repair failed: {e}")
                raise

        def escape_invalid_backslashes(s: str) -> str:
            placeholders = {
                "\\\\": "__ESC_BS__",
                '\\"': "__ESC_QUOTE__",
                '\\/': "__ESC_SLASH__",
                '\\b': "__ESC_B__",
                '\\f': "__ESC_F__",
                '\\n': "__ESC_N__",
                '\\r': "__ESC_R__",
                '\\t': "__ESC_T__",
            }
            for k, v in placeholders.items():
                s = s.replace(k, v)
            s = re.sub(r"\\u([0-9a-fA-F]{4})", r"__ESC_U_\1__", s)
            s = s.replace('\\', r'\\\\')
            s = re.sub(r"__ESC_U_([0-9a-fA-F]{4})__", r"\\u\1", s)
            for k, v in placeholders.items():
                s = s.replace(v, k)
            return s

        candidate_fixed = escape_invalid_backslashes(candidate)
        try:
            return json.loads(candidate_fixed)
        except json.JSONDecodeError as e:
            raw_path = Path(cfg['io']['output_dir']) / f"raw_{file_stem}.txt"
            raw_path.write_text(content, encoding='utf-8')
            logging.error(f"JSON parse failed after fixes: {e}. Raw response saved to {raw_path}")
            # 最终尝试：LLM 修复
            return repair_json_via_llm(content, cfg)


def split_by_h1_sections(text: str) -> List[Dict[str, Any]]:
    lines = text.splitlines()
    sections: List[Dict[str, Any]] = []
    current_title = None
    current_lines: List[str] = []
    for line in lines:
        if line.startswith('# ') and not line.startswith('##'):
            if current_title is not None:
                sections.append({"title": current_title.strip('# ').strip(), "text": "\n".join(current_lines).strip()})
                current_lines = []
            current_title = line
        else:
            current_lines.append(line)
    if current_title is not None:
        sections.append({"title": current_title.strip('# ').strip(), "text": "\n".join(current_lines).strip()})
    else:
        sections.append({"title": "文档", "text": text})
    return sections


def split_by_h1_for_charts(text: str) -> List[Dict[str, Any]]:
    """按H1标题拆分文本，用于图表提取"""
    lines = text.splitlines()
    sections: List[Dict[str, Any]] = []
    current_title = None
    current_lines: List[str] = []
    for line in lines:
        if line.startswith('# ') and not line.startswith('##'):
            if current_title is not None:
                sections.append({"title": current_title.strip('# ').strip(), "text": "\n".join(current_lines).strip()})
                current_lines = []
            current_title = line
        else:
            current_lines.append(line)
    if current_title is not None:
        sections.append({"title": current_title.strip('# ').strip(), "text": "\n".join(current_lines).strip()})
    else:
        sections.append({"title": "文档", "text": text})
    return sections


def extract_charts_from_text(text: str, filename: str, cfg: Dict[str, Any], language: str = "zh") -> List[Dict[str, Any]]:
    """从文本中提取图片和表格，创建独立的chunk（多线程版本）"""
    llm_cfg = cfg['llm']
    model = llm_cfg['model']
    file_stem = Path(filename).stem
    
    # 检查文本中是否包含图片或表格
    has_images = '![](' in text
    has_tables = '|' in text and '\n|' in text
    
    if not has_images and not has_tables:
        return []
    
    # 按H1标题拆分文本
    sections = split_by_h1_for_charts(text)
    
    def process_section_for_charts(sidx: int, sec_title_local: str, sec_text_local: str) -> List[Dict[str, Any]]:
        """处理单个章节的图表提取"""
        if not sec_text_local.strip():
            return []
        
        # 检查该章节是否包含图片或表格
        section_has_images = '![](' in sec_text_local
        section_has_tables = '|' in sec_text_local and '\n|' in sec_text_local
        
        if not section_has_images and not section_has_tables:
            return []
        
        client_local = OpenAICompatibleClient(
            llm_cfg['base_url'], llm_cfg['api_key'], llm_cfg.get('request_timeout', 120)
        )
        
        combined_text = f"# {sec_title_local}\n\n{sec_text_local}" if sec_title_local else sec_text_local
        
        # 根据检测到的语言添加语言要求
        if language == "zh":
            user_message = f"请从以下文本中提取所有图片和表格，**请用中文**生成所有描述、标题和说明文字：\n\n{combined_text}"
        else:
            user_message = f"Please extract all images and tables from the following text. **Generate all descriptions, titles and explanatory text in English**:\n\n{combined_text}"
        
        messages = [
            {"role": "system", "content": CHART_EXTRACTION_PROMPT},
            {"role": "user", "content": user_message}
        ]
        
        try:
            content_local = client_local.chat.completions.create(model=model, messages=messages)
            logging.debug(f"Chart extraction raw content (first 500 chars): {content_local[:500]!r}")
            result_local = parse_llm_json_or_fallback(content_local, cfg, f"{file_stem}_charts_s{sidx}")
            
            chart_chunks = []
            for ch in result_local.get('chunks', []):
                old_id = ch.get('id')
                new_id = f"{file_stem}__chart__s{sidx}__{old_id}"
                ch['id'] = new_id
                ch['file'] = filename
                ch['chunk_type'] = 'chart'
                
                # 处理title_path
                tp = ch.get('title_path')
                if isinstance(tp, list):
                    tp_str = ' > '.join([str(x).strip() for x in tp if str(x).strip()])
                elif isinstance(tp, str):
                    tp_str = tp
                else:
                    tp_str = str(tp) if tp is not None else ''
                ch['title_path'] = f"{file_stem} > {tp_str}" if tp_str else f"{file_stem}"
                
                chart_chunks.append(ch)
            
            return chart_chunks
            
        except Exception as e:
            logging.error(f"Failed to extract charts from section {sidx} of {filename}: {e}")
            return []
    
    # 使用多线程处理各个章节
    chunk_cfg = cfg.get('chunk', {})
    runtime_cfg = cfg.get('runtime', {})
    concurrency = int(chunk_cfg.get('concurrency', runtime_cfg.get('concurrency', 4)))
    
    results_by_index: Dict[int, List[Dict[str, Any]]] = {}
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        future_to_idx = {}
        for sidx, sec in enumerate(sections, start=1):
            future = ex.submit(process_section_for_charts, sidx, sec.get('title', ''), sec.get('text', ''))
            future_to_idx[future] = sidx
        for future, idx in list(future_to_idx.items()):
            results_by_index[idx] = future.result()
    
    # 合并所有结果
    all_chart_chunks = []
    for sidx in sorted(results_by_index.keys()):
        for ch in results_by_index[sidx]:
            all_chart_chunks.append(ch)
    
    logging.info(f"Extracted {len(all_chart_chunks)} chart chunks from {filename}")
    return all_chart_chunks


def call_llm_on_file(filename: str, text: str, cfg: Dict[str, Any], virtual_chunk_enabled: bool = True, source_file_path: str = None) -> Dict[str, Any]:
    """对论文全文进行处理，生成检索摘要
    
    Args:
        filename: 文件名（用于生成ID）
        text: 论文文本内容
        cfg: 配置字典
        virtual_chunk_enabled: 是否启用虚拟chunk（已废弃）
        source_file_path: 源文件绝对路径（PDF或MD文件）
    """
    llm_cfg = cfg['llm']
    model = llm_cfg['model']
    file_stem = Path(filename).stem

    # 创建LLM客户端
    client = OpenAICompatibleClient(
        llm_cfg['base_url'], llm_cfg['api_key'], llm_cfg.get('request_timeout', 120)
    )

    # 构建消息
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_user_prompt(text, cfg)}
    ]

    # 调用LLM
    logging.info(f"Processing full text of {filename} (length={len(text)})")
    content = client.chat.completions.create(model=model, messages=messages)
    logging.debug(f"Raw LLM content (first 500 chars): {content[:500]!r}")
    
    # 打印完整的LLM输出供检查
    print("\n" + "="*80)
    print(f"LLM输出 - 文件: {filename}")
    print("="*80)
    print(content)
    print("="*80 + "\n")

    # 解析JSON结果
    result = parse_llm_json_or_fallback(content, cfg, file_stem)
    
    # 验证并补充字段
    paragraph_summaries = result.get("paragraph_summaries", [])
    # 确保 paragraph_summaries 是列表类型
    if not isinstance(paragraph_summaries, list):
        if isinstance(paragraph_summaries, str):
            # 如果返回的是字符串，尝试解析
            try:
                paragraph_summaries = json.loads(paragraph_summaries)
            except:
                paragraph_summaries = []
        else:
            paragraph_summaries = []
    
    # 获取标题，用于生成文件名
    title = result.get("title", "")
    # 清理标题，移除不适合作为文件名的字符
    safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
    safe_title = safe_title.replace(' ', '_')[:100]  # 限制长度
    if not safe_title:
        safe_title = file_stem
    
    summary = {
        "id": f"{file_stem}__summary",
        "file": filename,
        "title": title,
        "authors": result.get("authors", ""),
        "summary": result.get("summary", ""),
        "paragraph_summaries": paragraph_summaries,  # 段落简要列表
        "original_text": text,  # 保存原始论文文本
        "source_file_path": str(source_file_path) if source_file_path else None,  # PDF源文件绝对路径
        "safe_title": safe_title,  # 用于文件名的安全标题
    }

    return {"summary": summary}


def write_file_jsonl(out_dir: Path, file_stem: str, summary: Dict[str, Any]):
    """写入论文摘要到JSONL文件（使用标题作为文件名）"""
    # 优先使用safe_title作为文件名，如果没有则使用file_stem
    safe_title = summary.get("safe_title") or file_stem
    out_path = out_dir / f"{safe_title}.jsonl"
    
    # 如果文件已存在，检查是否是同一篇论文（通过标题判断）
    if out_path.exists():
        try:
            with out_path.open('r', encoding='utf-8') as f:
                existing_data = json.loads(f.readline())
                existing_title = existing_data.get('title', '')
                if existing_title == summary.get('title', ''):
                    logging.info(f"File already exists with same title, overwriting: {out_path}")
                else:
                    # 标题不同，添加时间戳避免冲突
                    import time
                    timestamp = int(time.time())
                    out_path = out_dir / f"{safe_title}_{timestamp}.jsonl"
        except Exception as e:
            logging.warning(f"Error checking existing file: {e}, will overwrite")
    
    with out_path.open('w', encoding='utf-8') as f:
        f.write(json.dumps({"type": "summary", **summary}, ensure_ascii=False) + "\n")
    logging.info(f"Wrote file: {out_path}")


def detect_language(text: str) -> str:
    """简单的语言检测，基于文本特征"""
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    english_chars = len(re.findall(r'[a-zA-Z]', text))
    total_chars = max(chinese_chars + english_chars, 1)
    
    chinese_ratio = chinese_chars / total_chars
    if chinese_ratio > 0.3:
        return "zh"
    else:
        return "en"


def add_metadata_to_summary(summary: Dict[str, Any], standard: str, language: str, file_name: str) -> Dict[str, Any]:
    """为摘要添加标准体系和语言元数据"""
    summary['standard'] = standard
    summary['language'] = language
    summary['source_file'] = file_name
    return summary


def process_standard_directory(cfg: Dict[str, Any], standard: str, standard_cfg: Dict[str, Any]) -> Tuple[int, int]:
    """处理单个标准体系的目录"""
    input_dir = Path(cfg['io']['input_dir']) / standard
    chunk_cfg = cfg.get('chunk', {})
    out_dir = Path(chunk_cfg.get('out_dir', cfg['io']['output_dir'])) / standard
    
    if not input_dir.exists():
        logging.warning(f"Standard directory not found: {input_dir}")
        return 0, 0
    
    ensure_out_dir(str(out_dir))
    
    # 扫描标准目录下的所有md文件
    md_files = sorted([p.name for p in input_dir.glob('*.md')])
    if not md_files:
        logging.warning(f"No .md files found in {input_dir}")
        return 0, 0
    
    files = load_markdowns(str(input_dir), md_files)
    logging.info(f"Standard {standard}: Found {len(files)} files")
    
    # 文件级别并行处理
    def process_single_file(fname: str, text: str) -> Tuple[str, bool]:
        try:
            logging.info(f"Processing {standard} file={fname} size={len(text)}")
            file_stem = Path(fname).stem
            target_path = out_dir / f"{file_stem}.jsonl"
            override = bool(standard_cfg.get('chunk_override', False))
            if target_path.exists() and not override:
                logging.info(f"Skip existing (override=false): {target_path}")
                return fname, True
            
            # 处理全文，生成摘要
            # 获取源文件路径（如果是extra_input中的文件）
            source_path = None
            if 'extra_input' in str(fname):
                source_path = str(Path(fname).resolve())
            result = call_llm_on_file(fname, text, cfg, virtual_chunk_enabled=False, source_file_path=source_path)
            summary = result.get('summary', {})
            
            if not summary:
                logging.error(f"No summary generated for {fname}")
                return fname, False
            
            # 检测语言（优先使用original_language，其次使用language，最后自动检测）
            detected_language = standard_cfg.get('original_language', 
                                               standard_cfg.get('language', detect_language(text)))
            
            # 添加元数据
            summary = add_metadata_to_summary(summary, standard, detected_language, fname)
            
            write_file_jsonl(out_dir, file_stem, summary)
            logging.info(f"Completed processing {standard} file={fname}")
            return fname, True
        except Exception as e:
            logging.error(f"Failed to process {standard} file={fname}: {e}")
            return fname, False
    
    # 获取并发度配置
    runtime_cfg = cfg.get('runtime', {})
    file_concurrency = int(chunk_cfg.get('file_concurrency', 2))
    
    successful_files = []
    failed_files = []
    
    with ThreadPoolExecutor(max_workers=file_concurrency) as file_executor:
        future_to_file = {}
        for fname, text in files.items():
            future = file_executor.submit(process_single_file, fname, text)
            future_to_file[future] = fname
        
        for future in as_completed(future_to_file):
            fname = future_to_file[future]
            try:
                processed_fname, success = future.result()
                if success:
                    successful_files.append(processed_fname)
                else:
                    failed_files.append(processed_fname)
            except Exception as e:
                logging.error(f"Unexpected error processing {standard} file={fname}: {e}")
                failed_files.append(fname)
    
    logging.info(f"Standard {standard}: {len(successful_files)} successful, {len(failed_files)} failed")
    return len(successful_files), len(failed_files)


def main():
    parser = argparse.ArgumentParser(description="LLM 驱动的论文检索摘要生成（多标准体系支持）")
    parser.add_argument('-c', '--config', default='../config.yaml')
    parser.add_argument('--log-level', default=None, help='覆盖配置中的日志级别')
    parser.add_argument('--standard', default=None, help='仅处理指定的标准体系（如 GB），默认处理所有启用的标准')
    args = parser.parse_args()

    cfg = read_config(args.config)

    out_dir = Path(cfg['io']['output_dir'])
    ensure_out_dir(str(out_dir))
    log_file = cfg.get('runtime', {}).get('log_file') or str(out_dir / 'run.log')
    log_level_str = args.log_level or cfg.get('runtime', {}).get('log_level', 'info')
    level = getattr(logging, str(log_level_str).upper(), logging.INFO)
    logging.basicConfig(
        level=level,
        format='%(asctime)s %(levelname)s %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(),
        ],
    )
    logging.info(f"Using config: {args.config}")

    # 获取标准体系配置
    standards_cfg = cfg.get('standards', {})
    if not standards_cfg:
        logging.error("No standards configuration found in config file")
        return

    # 确定要处理的标准体系
    if args.standard:
        if args.standard not in standards_cfg:
            logging.error(f"Standard '{args.standard}' not found in configuration")
            return
        target_standards = [args.standard]
    else:
        # 处理所有启用的标准体系
        target_standards = [std for std, cfg_dict in standards_cfg.items() 
                          if cfg_dict.get('enabled', True)]

    if not target_standards:
        logging.warning("No enabled standards found to process")
        return

    logging.info(f"Processing standards: {target_standards}")

    # 处理每个标准体系
    total_successful = 0
    total_failed = 0
    
    for standard in target_standards:
        standard_cfg = standards_cfg[standard]
        logging.info(f"Processing standard: {standard} ({standard_cfg.get('description', '')})")
        
        successful, failed = process_standard_directory(cfg, standard, standard_cfg)
        total_successful += successful
        total_failed += failed
    
    # 输出总体统计
    logging.info(f"All standards processing completed: {total_successful} successful, {total_failed} failed")
    print(f"Multi-standard summary processing completed")
    print(f"Total: {total_successful} files successful, {total_failed} files failed")
    print(f"Processed standards: {', '.join(target_standards)}")


if __name__ == '__main__':
    main()


