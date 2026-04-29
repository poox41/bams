"""
查询意图解析模块
基于LLM识别用户查询的目标标准体系和查询意图
"""

import json
import logging
import re
from typing import Dict, Any, List, Optional, Tuple
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type


class QueryIntentParser:
    """查询意图解析器"""
    
    def __init__(self, cfg: Dict[str, Any]):
        self.cfg = cfg
        self.standards_cfg = cfg.get('standards', {})
        self.llm_cfg = cfg.get('chat', {})
        
        # 准备LLM客户端
        self.client = httpx.Client(
            base_url=self.llm_cfg['llm_base_url'].rstrip('/'),
            timeout=60,
            headers={'Authorization': f'Bearer {self.llm_cfg["llm_api_key"]}'}
        )
        
        # 构建标准体系关键词映射
        self.standard_keywords = {}
        for standard, standard_cfg in self.standards_cfg.items():
            if standard_cfg.get('enabled', True):
                keywords = standard_cfg.get('keywords', [])
                self.standard_keywords[standard] = keywords

    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        standards_info = []
        for standard, standard_cfg in self.standards_cfg.items():
            if not standard_cfg.get('enabled', True):
                continue
                
            keywords = ', '.join(standard_cfg.get('keywords', []))
            description = standard_cfg.get('description', '')
            standards_info.append(f"- {standard}: {description} (关键词: {keywords})")
        
        standards_list = '\n'.join(standards_info)
        
        return f"""你是一个专业的技术标准查询意图分析助手。你的任务是分析用户的查询，识别用户想要查询的标准体系。

可用的标准体系：
{standards_list}

分析规则：
1. 根据查询中的关键词、标准编号、或明确提及来识别目标标准体系
2. 如果查询明确提到某个标准体系的关键词，优先选择该体系
3. 如果查询涉及多个标准体系，设置为多标准查询
4. 如果查询没有明确指向特定标准，默认选择GB（中国国标）
5. 注意标准编号格式，如"GB 7258"、"EN 123"、"ASTM D123"等

输出格式（严格JSON）：
{{
  "target_standards": ["GB", "EN"],  // 目标标准体系列表
  "query_type": "single|multi",      // single: 单标准查询, multi: 多标准融合查询
  "confidence": 0.8,                 // 置信度 (0-1)
  "reasoning": "识别理由说明",
  "detected_keywords": ["关键词1", "关键词2"]  // 识别到的关键词
}}

示例：
- "GB 7258汽车安全标准" → {{"target_standards": ["GB"], "query_type": "single", "confidence": 0.9}}
- "汽车安全标准" → {{"target_standards": ["GB"], "query_type": "single", "confidence": 0.6}}
- "欧标和美标的碰撞测试对比" → {{"target_standards": ["EN", "US"], "query_type": "multi", "confidence": 0.9}}
- "电动汽车安全要求" → {{"target_standards": ["GB"], "query_type": "single", "confidence": 0.5}}
"""

    def _extract_standard_patterns(self, query: str) -> Dict[str, List[str]]:
        """提取查询中的标准模式"""
        patterns = {}
        
        # 标准编号模式
        standard_patterns = {
            'GB': [r'\bGB\s*[/\s-]?\s*T?\s*\d+', r'\bGBT?\s+\d+'],
            'EN': [r'\bEN\s+\d+', r'\bEUR?\s+\d+'],
            'US': [r'\bASTM\s+[A-Z]?\d+', r'\bSAE\s+[A-Z]?\d+', r'\bANSI\s+[A-Z]?\d+']
        }
        
        for standard, regexes in standard_patterns.items():
            matches = []
            for regex in regexes:
                matches.extend(re.findall(regex, query, re.IGNORECASE))
            if matches:
                patterns[standard] = matches
        
        # 关键词匹配
        for standard, keywords in self.standard_keywords.items():
            matched_keywords = []
            for keyword in keywords:
                if keyword.lower() in query.lower():
                    matched_keywords.append(keyword)
            if matched_keywords:
                if standard not in patterns:
                    patterns[standard] = []
                patterns[standard].extend(matched_keywords)
        
        return patterns

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException, httpx.ConnectError))
    )
    def _call_llm_analyze(self, query: str, detected_patterns: Dict[str, List[str]]) -> Dict[str, Any]:
        """调用LLM分析查询意图"""
        
        user_prompt = f"""请分析以下查询的标准体系意图：

查询: {query}

已检测到的模式:
{json.dumps(detected_patterns, ensure_ascii=False, indent=2)}

请严格按照JSON格式输出分析结果。"""

        messages = [
            {"role": "system", "content": self._build_system_prompt()},
            {"role": "user", "content": user_prompt}
        ]
        
        payload = {
            'model': self.llm_cfg['llm_model'],
            'messages': messages,
            'temperature': 0.2,
            'max_tokens': 500
        }
        
        response = self.client.post('/chat/completions', json=payload)
        response.raise_for_status()
        
        data = response.json()
        content = data['choices'][0]['message']['content'].strip()
        
        # 尝试解析JSON
        try:
            # 清理可能的markdown格式
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            result = json.loads(content)
            return result
        except json.JSONDecodeError as e:
            logging.error(f"Failed to parse LLM response as JSON: {content}")
            # 返回默认结果
            return {
                "target_standards": ["GB"],
                "query_type": "single",
                "confidence": 0.3,
                "reasoning": "LLM响应解析失败，使用默认配置",
                "detected_keywords": []
            }

    def parse_query_intent(self, query: str) -> Dict[str, Any]:
        """解析查询意图
        
        Args:
            query: 用户查询
            
        Returns:
            解析结果字典，包含target_standards, query_type, confidence等
        """
        # 规则预处理
        detected_patterns = self._extract_standard_patterns(query)
        
        # 如果规则能明确识别，直接返回
        if len(detected_patterns) == 1:
            standard = list(detected_patterns.keys())[0]
            return {
                "target_standards": [standard],
                "query_type": "single",
                "confidence": 0.8,
                "reasoning": f"通过规则明确识别到标准体系: {standard}",
                "detected_keywords": detected_patterns[standard],
                "method": "rule_based"
            }
        elif len(detected_patterns) > 1:
            standards = list(detected_patterns.keys())
            return {
                "target_standards": standards,
                "query_type": "multi",
                "confidence": 0.8,
                "reasoning": f"通过规则识别到多个标准体系: {', '.join(standards)}",
                "detected_keywords": sum(detected_patterns.values(), []),
                "method": "rule_based"
            }
        
        # 规则无法识别，调用LLM
        try:
            result = self._call_llm_analyze(query, detected_patterns)
            result["method"] = "llm_based"
            
            # 验证结果有效性
            available_standards = [std for std, cfg in self.standards_cfg.items() 
                                 if cfg.get('enabled', True)]
            
            # 过滤掉不可用的标准
            valid_standards = [std for std in result.get("target_standards", []) 
                             if std in available_standards]
            
            if not valid_standards:
                valid_standards = ["GB"]  # 默认使用GB
            
            result["target_standards"] = valid_standards
            
            return result
            
        except Exception as e:
            logging.error(f"Query intent parsing failed: {e}")
            # 返回默认结果
            return {
                "target_standards": ["GB"],
                "query_type": "single",
                "confidence": 0.2,
                "reasoning": "解析失败，使用默认标准GB",
                "detected_keywords": [],
                "method": "fallback"
            }

    def should_merge_standards(self, intent_result: Dict[str, Any]) -> bool:
        """判断是否需要进行多标准融合查询"""
        return (intent_result.get("query_type") == "multi" and 
                len(intent_result.get("target_standards", [])) > 1 and
                intent_result.get("confidence", 0) > 0.5)

    def close(self):
        """关闭客户端连接"""
        if hasattr(self, 'client'):
            self.client.close()


def test_query_intent_parser():
    """测试查询意图解析器"""
    import yaml
    
    # 加载配置
    with open('../config.yaml', 'r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
    
    parser = QueryIntentParser(cfg)
    
    # 测试查询
    test_queries = [
        "GB 7258机动车运行安全技术条件",
        "汽车安全带标准要求",
        "EN 12345欧洲汽车标准",
        "欧标和美标的碰撞测试对比",
        "ASTM汽车材料标准",
        "电动汽车电池安全要求",
        "请对比中国国标和欧洲标准的差异",
        "automotive safety standards"
    ]
    
    for query in test_queries:
        print(f"查询: {query}")
        result = parser.parse_query_intent(query)
        print(f"结果: {json.dumps(result, ensure_ascii=False, indent=2)}")
        print("-" * 60)
    
    parser.close()


if __name__ == '__main__':
    test_query_intent_parser()
