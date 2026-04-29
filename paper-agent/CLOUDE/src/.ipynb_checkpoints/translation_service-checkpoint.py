"""
查询翻译服务模块
支持跨语言BM25检索的轻量级查询翻译
"""

import json
import hashlib
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type


class TranslationService:
    """查询翻译服务"""
    
    def __init__(self, cfg: Dict[str, Any]):
        self.cfg = cfg
        self.translation_cfg = cfg.get('translation', {})
        self.enabled = self.translation_cfg.get('enabled', True)
        
        if self.enabled:
            self.base_url = self.translation_cfg['base_url'].rstrip('/')
            self.api_key = self.translation_cfg['api_key']
            self.model = self.translation_cfg['model']
            self.cache_dir = Path(self.translation_cfg.get('cache_dir', '../translation_cache'))
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            
            self.client = httpx.Client(
                base_url=self.base_url,
                timeout=60,
                headers={'Authorization': f'Bearer {self.api_key}'}
            )
        else:
            logging.info("Translation service is disabled")

    def detect_language(self, text: str) -> str:
        """简单的语言检测"""
        import re
        
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        total_chars = max(chinese_chars + english_chars, 1)
        
        chinese_ratio = chinese_chars / total_chars
        if chinese_ratio > 0.3:
            return "zh"
        else:
            return "en"

    def _get_cache_key(self, query: str, source_lang: str, target_lang: str) -> str:
        """生成缓存键"""
        content = f"{query}|{source_lang}|{target_lang}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    def _load_from_cache(self, cache_key: str) -> Optional[str]:
        """从缓存加载翻译结果"""
        cache_file = self.cache_dir / f"{cache_key}.json"
        if cache_file.exists():
            try:
                with cache_file.open('r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('translation')
            except Exception as e:
                logging.warning(f"Failed to load cache {cache_key}: {e}")
        return None

    def _save_to_cache(self, cache_key: str, query: str, translation: str, source_lang: str, target_lang: str):
        """保存翻译结果到缓存"""
        cache_file = self.cache_dir / f"{cache_key}.json"
        try:
            with cache_file.open('w', encoding='utf-8') as f:
                json.dump({
                    'query': query,
                    'translation': translation,
                    'source_lang': source_lang,
                    'target_lang': target_lang,
                    'timestamp': str(Path().stat().st_mtime)
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logging.warning(f"Failed to save cache {cache_key}: {e}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException, httpx.ConnectError))
    )
    def _call_llm_translate(self, query: str, source_lang: str, target_lang: str) -> str:
        """调用LLM进行翻译"""
        lang_map = {
            'zh': '中文',
            'en': '英文'
        }
        
        source_name = lang_map.get(source_lang, source_lang)
        target_name = lang_map.get(target_lang, target_lang)
        
        system_prompt = f"""你是一个专业的技术文档翻译助手。请将用户输入的查询从{source_name}翻译成{target_name}。

翻译要求：
1. 保持技术术语的准确性
2. 保留查询的原始意图和关键词
3. 适用于技术标准和法规文档的检索
4. 只输出翻译结果，不要添加任何解释

例如：
- "汽车安全带要求" → "vehicle seat belt requirements"
- "side impact standards" → "侧面碰撞标准"
"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ]
        
        payload = {
            'model': self.model,
            'messages': messages,
            'temperature': 0.1,
            'max_tokens': 200
        }
        
        response = self.client.post('/chat/completions', json=payload)
        response.raise_for_status()
        
        data = response.json()
        translation = data['choices'][0]['message']['content'].strip()
        
        return translation

    def translate_query(self, query: str, target_lang: str, source_lang: str = None) -> str:
        """翻译查询语句
        
        Args:
            query: 原始查询
            target_lang: 目标语言 (zh/en)
            source_lang: 源语言，如果为None则自动检测
            
        Returns:
            翻译后的查询
        """
        if not self.enabled:
            return query
            
        # 自动检测源语言
        if source_lang is None:
            source_lang = self.detect_language(query)
        
        # 如果源语言和目标语言相同，直接返回
        if source_lang == target_lang:
            return query
        
        # 检查缓存
        cache_key = self._get_cache_key(query, source_lang, target_lang)
        cached_result = self._load_from_cache(cache_key)
        if cached_result:
            logging.debug(f"Translation cache hit: {query} -> {cached_result}")
            return cached_result
        
        try:
            # 调用LLM翻译
            translation = self._call_llm_translate(query, source_lang, target_lang)
            
            # 保存到缓存
            self._save_to_cache(cache_key, query, translation, source_lang, target_lang)
            
            logging.info(f"Translated query: {query} ({source_lang}) -> {translation} ({target_lang})")
            return translation
            
        except Exception as e:
            logging.error(f"Translation failed for query '{query}': {e}")
            # 翻译失败时返回原查询
            return query

    def translate_for_standards(self, query: str, target_standards: List[str], standards_cfg: Dict[str, Any]) -> Dict[str, str]:
        """为多个标准体系翻译查询
        
        Args:
            query: 原始查询
            target_standards: 目标标准体系列表
            standards_cfg: 标准体系配置
            
        Returns:
            Dict[standard] = translated_query
        """
        source_lang = self.detect_language(query)
        translations = {}
        
        for standard in target_standards:
            standard_cfg = standards_cfg.get(standard, {})
            # 优先使用original_language，其次使用language
            target_lang = standard_cfg.get('original_language', standard_cfg.get('language', 'zh'))
            
            if source_lang != target_lang:
                translations[standard] = self.translate_query(query, target_lang, source_lang)
            else:
                translations[standard] = query
                
        return translations

    def close(self):
        """关闭客户端连接"""
        if hasattr(self, 'client'):
            self.client.close()


def test_translation_service():
    """测试翻译服务"""
    import yaml
    
    # 加载配置
    with open('../config.yaml', 'r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
    
    service = TranslationService(cfg)
    
    # 测试中英互译
    queries = [
        "汽车安全带标准要求",
        "vehicle side impact test",
        "电动汽车电池安全",
        "automotive lighting regulations"
    ]
    
    for query in queries:
        source_lang = service.detect_language(query)
        target_lang = 'en' if source_lang == 'zh' else 'zh'
        
        print(f"Original: {query} ({source_lang})")
        translated = service.translate_query(query, target_lang)
        print(f"Translated: {translated} ({target_lang})")
        print("-" * 50)
    
    service.close()


if __name__ == '__main__':
    test_translation_service()
