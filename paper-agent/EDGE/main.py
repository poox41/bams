import os
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS, cross_origin
import random
import torch
import numpy as np
import ollama
import fitz  # PyMuPDF
import json
import re
from typing import List, Dict
from werkzeug.utils import secure_filename

app = Flask(__name__, template_folder='templates')
CORS(app)

# 配置JSON输出不转义Unicode字符
app.config['JSON_AS_ASCII'] = False

# 配置上传
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'md', 'doc', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

class PaperProcessor:
    """论文处理器"""
    def extract_text_from_file(self, file_path: str) -> str:
        """从文件提取文本"""
        if file_path.endswith('.pdf'):
            return self.extract_text_from_pdf(file_path)
        elif file_path.endswith(('.txt', '.md')):
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            raise ValueError("不支持的文件格式")
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """从PDF提取文本"""
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text

# 初始化处理器
paper_processor = PaperProcessor()

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_request_data():
    """安全地获取请求数据"""
    try:
        # 检查是否为JSON请求
        if request.content_type and 'application/json' in request.content_type:
            return request.get_json() or {}
        else:
            # Form数据请求
            return request.form.to_dict()
    except Exception:
        return {}

def get_text_content():
    """从请求中获取文本内容"""
    text_content = ''
    
    # 获取请求数据
    data = get_request_data()
    text_content = data.get('text_content', '')
    
    # 处理文件上传（仅在非JSON请求时）
    if not text_content and hasattr(request, 'files') and 'file' in request.files:
        file = request.files['file']
        if file.filename != '' and allowed_file(file.filename):
            # 保存上传的文件
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(file_path)
            
            try:
                # 提取文件内容
                text_content = paper_processor.extract_text_from_file(file_path)
            finally:
                # 删除临时文件
                if os.path.exists(file_path):
                    os.remove(file_path)
    
    return text_content, data

def create_json_response(data):
    """创建不转义Unicode的JSON响应"""
    response = app.response_class(
        response=json.dumps(data, ensure_ascii=False, indent=2),
        status=200,
        mimetype='application/json; charset=utf-8'
    )
    return response

# API 1: 语法检查
@app.route('/api/grammar-check', methods=['POST'])
@cross_origin()
def grammar_check_api():
    """语法检查API"""
    try:
        text_content, request_data = get_text_content()
        
        if not text_content:
            return create_json_response({
                'error': '请提供文本内容或上传文件'
            })
        
        # 使用LLM进行语法检查和修正
        prompt = f"""
请对以下文本进行语法检查和修正，直接返回修正后的文本，不要添加任何解释或说明。

原文：
{text_content}
"""
        
        response = ollama.chat(
            model='deepseek-r1:14b',
            messages=[{
                'role': 'user',
                'content': prompt
            }],
            options={
                'temperature': 0.1,
                'seed': 1999
            }
        )
        
        corrected_text = response['message']['content']
        # 清理可能的思考过程标记
        if '</think>' in corrected_text:
            corrected_text = corrected_text.split('</think>')[-1].strip()
        
        return create_json_response({
            'raw': text_content,
            'new': corrected_text
        })
        
    except Exception as e:
        return create_json_response({
            'error': f'语法检查过程中出现错误: {str(e)}'
        })

# API 2: 规范润色
@app.route('/api/polish', methods=['POST'])
@cross_origin()
def polish_api():
    """规范润色API"""
    try:
        text_content, request_data = get_text_content()
        
        if not text_content:
            return create_json_response({
                'error': '请提供文本内容或上传文件'
            })
        
        # 获取润色类型（学术/正式），默认为学术
        polish_type = request_data.get('polish_type', 'academic')
        
        if polish_type == 'academic':
            prompt = f"""
请对以下文本进行学术规范润色，要求：
1. 保持学术严谨性和客观性
2. 优化句式结构，提高可读性  
3. 确保术语使用准确
4. 符合学术写作规范
5. 保持原意不变

请直接返回润色后的文本，不要添加解释。

原文：
{text_content}
"""
        else:  # formal
            prompt = f"""
请对以下文本进行正式规范润色，要求：
1. 使用正式、专业的词汇和句式
2. 避免口语化表达
3. 确保逻辑清晰
4. 保持专业性
5. 符合正式文体要求

请直接返回润色后的文本，不要添加解释。

原文：
{text_content}
"""
        
        response = ollama.chat(
            model='deepseek-r1:14b',
            messages=[{
                'role': 'user',
                'content': prompt
            }],
            options={
                'temperature': 0.3,
                'seed': 1999
            }
        )
        
        polished_text = response['message']['content']
        # 清理可能的思考过程标记
        if '</think>' in polished_text:
            polished_text = polished_text.split('</think>')[-1].strip()
        
        return create_json_response({
            'raw': text_content,
            'new': polished_text
        })
        
    except Exception as e:
        return create_json_response({
            'error': f'规范润色过程中出现错误: {str(e)}'
        })

# API 3: 智能翻译
@app.route('/api/translate', methods=['POST'])
@cross_origin()
def translate_api():
    """智能翻译API"""
    try:
        text_content, request_data = get_text_content()
        
        if not text_content:
            return create_json_response({
                'error': '请提供文本内容或上传文件'
            })
        
        # 获取翻译方向
        translate_direction = request_data.get('direction', 'auto')
        
        # 自动检测语言（简单版本）
        if translate_direction == 'auto':
            # 检测中文字符比例
            chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text_content))
            total_chars = len(text_content.replace(' ', '').replace('\n', ''))
            
            if total_chars > 0 and chinese_chars / total_chars > 0.3:
                translate_direction = 'cn_to_en'
            else:
                translate_direction = 'en_to_cn'
        
        if translate_direction == 'cn_to_en':
            prompt = f"""
请将以下中文文本翻译成地道的英文，要求：
1. 符合英文学术/正式写作习惯
2. 术语翻译准确
3. 句式地道自然
4. 保持原文逻辑结构
5. 语法正确，表达流畅

请直接返回英文翻译，不要添加解释。

中文原文：
{text_content}
"""
        else:  # en_to_cn
            prompt = f"""
请将以下英文文本翻译成规范的中文，要求：
1. 符合中文学术/正式表达习惯
2. 术语翻译准确
3. 表达流畅自然
4. 保持原文逻辑结构
5. 语法正确，符合中文表达习惯

请直接返回中文翻译，不要添加解释。

英文原文：
{text_content}
"""
        
        response = ollama.chat(
            model='deepseek-r1:14b',
            messages=[{
                'role': 'user',
                'content': prompt
            }],
            options={
                'temperature': 0.2,
                'seed': 1999
            }
        )
        
        translated_text = response['message']['content']
        # 清理可能的思考过程标记
        if '</think>' in translated_text:
            translated_text = translated_text.split('</think>')[-1].strip()
        
        return create_json_response({
            'raw': text_content,
            'new': translated_text
        })
        
    except Exception as e:
        return create_json_response({
            'error': f'智能翻译过程中出现错误: {str(e)}'
        })

# 辅助API：文件上传预处理
@app.route('/api/extract-text', methods=['POST'])
@cross_origin()
def extract_text_api():
    """文件文本提取API"""
    try:
        text_content, request_data = get_text_content()
        
        if not text_content:
            return create_json_response({
                'error': '请提供文本内容或上传文件'
            })
        
        return create_json_response({
            'success': True,
            'text_content': text_content,
            'length': len(text_content)
        })
        
    except Exception as e:
        return create_json_response({
            'error': f'文本提取过程中出现错误: {str(e)}'
        })

# 保留的辅助函数
def set_random_seed(seed: int) -> None:
    """设置随机种子确保结果可重现"""
    random.seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True

# 主页面（可选）
@app.route('/')
def index():
    return create_json_response({
        'message': '论文处理API服务',
        'endpoints': {
            'grammar_check': '/api/grammar-check',
            'polish': '/api/polish', 
            'translate': '/api/translate',
            'extract_text': '/api/extract-text'
        }
    })

if __name__ == '__main__':
    # 确保上传目录存在
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    # 设置随机种子
    set_random_seed(1999)
    app.run(debug=True, host='0.0.0.0', port=5000)