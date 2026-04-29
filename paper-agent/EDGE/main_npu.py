import os
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS, cross_origin
import random
import torch
import numpy as np
import openvino_genai as ov_genai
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

# 全局变量存储模型
pipe = None

def initialize_model():
    """初始化模型，只加载一次"""
    global pipe
    if pipe is None:
        model_path = r"C:\Users\ai\DeepSeek-R1-Distill-llama-8B-int4-ov-npu"
        print("正在初始化模型...")
        try:
            pipe = ov_genai.LLMPipeline(model_path, 'NPU')
            print("模型初始化成功!")
        except Exception as e:
            print(f"模型初始化失败: {e}")
            raise e
    return pipe

def generate_text(prompt: str, max_tokens: int = 2000, temperature: float = 0.7) -> str:
    """使用模型生成文本"""
    try:
        model_path = r"C:\Users\ai\DeepSeek-R1-Distill-llama-8B-int4-ov-npu"
        model = ov_genai.LLMPipeline(model_path, 'NPU')
        # 使用openvino_genai生成文本
        result = model.generate(prompt, max_new_tokens=max_tokens)
        print(prompt, result)
        
        # 清理可能的思考过程标记
        if '</think>' in result:
            result = result.split('</think>')[-1].strip()
        
        return result
    except Exception as e:
        raise Exception(f"文本生成失败: {str(e)}")

def generate_text(prompt: str, max_tokens: int = 2000, temperature: float = 0.7) -> str:
    """使用模型生成文本"""
    try:
        global pipe
        if pipe is None:
            pipe = initialize_model()
        
        # 创建生成配置
        config = ov_genai.GenerationConfig()
        config.max_new_tokens = min(max_tokens, 1000)  # 限制最大长度
        config.temperature = max(0.1, min(temperature, 1.0))  # 限制温度范围
        config.top_p = 0.8
        config.top_k = 40
        config.do_sample = True
        config.repetition_penalty = 1.1  # 防止重复
        
        # 尝试设置停止词（如果支持的话）
        try:
            # 常见的停止标记
            stop_tokens = ["<|endoftext|>", "</s>", "<|im_end|>", "\n\n\n"]
            if hasattr(config, 'stop_strings'):
                config.stop_strings = stop_tokens
            elif hasattr(config, 'eos_token_id'):
                # 如果有tokenizer，尝试获取停止token的ID
                if hasattr(pipe, 'get_tokenizer'):
                    tokenizer = pipe.get_tokenizer()
                    if hasattr(tokenizer, 'eos_token_id'):
                        config.eos_token_id = tokenizer.eos_token_id
        except Exception as e:
            print(f"设置停止词失败，继续执行: {e}")
        
        print(f"生成配置: max_tokens={config.max_new_tokens}, temp={config.temperature}")
        print(f"输入prompt长度: {len(prompt)}")
        
        # 使用配置生成文本
        result = pipe.generate(prompt, config)
        
        print(f"原始输出长度: {len(result)}")
        print(f"原始输出前100字符: {repr(result[:100])}")
        
        # 后处理清理
        result = post_process_output(result, prompt)
        
        print(f"清理后输出: {repr(result[:200])}")
        
        return result
        
    except Exception as e:
        print(f"文本生成错误: {e}")
        raise Exception(f"文本生成失败: {str(e)}")

def post_process_output(output: str, original_prompt: str) -> str:
    """后处理输出文本"""
    try:
        # 移除输入提示（如果模型重复了输入）
        if output.startswith(original_prompt):
            output = output[len(original_prompt):].strip()
        
        # 清理思考过程标记
        if '</think>' in output:
            parts = output.split('</think>')
            if len(parts) > 1:
                output = parts[-1].strip()
        
        # 移除常见的停止标记
        stop_markers = [
            '<|endoftext|>',
            '</s>',
            '<|im_end|>',
            '<|im_start|>',
            '_stop',
            'Over',
            'transparent',
            'tandem',
            'canonical'
        ]
        
        for marker in stop_markers:
            if marker in output:
                output = output.split(marker)[0]
        
        # 清理重复的换行和空格
        output = re.sub(r'\n{3,}', '\n\n', output)
        output = re.sub(r' {3,}', ' ', output)
        
        # 移除明显的重复模式
        lines = output.split('\n')
        cleaned_lines = []
        prev_line = ""
        
        for line in lines:
            line = line.strip()
            # 跳过空行和重复行
            if line and line != prev_line:
                # 检查是否是无意义的重复词
                words = line.split()
                if len(words) > 0:
                    # 如果一行中同一个词重复超过3次，跳过这行
                    word_counts = {}
                    for word in words:
                        word_counts[word] = word_counts.get(word, 0) + 1
                    
                    max_repeat = max(word_counts.values()) if word_counts else 0
                    if max_repeat <= 3:  # 允许适度重复
                        cleaned_lines.append(line)
                        prev_line = line
        
        result = '\n'.join(cleaned_lines).strip()
        
        # 最终长度限制
        if len(result) > 2000:
            result = result[:2000].rsplit('.', 1)[0] + '.'
        
        return result if result else "抱歉，生成的内容无法正常处理，请重试。"
        
    except Exception as e:
        print(f"后处理失败: {e}")
        return output.strip()[:500]  # 返回原始输出的前500字符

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

def create_json_response(data, status_code=200):
    """创建不转义Unicode的JSON响应"""
    response = app.response_class(
        response=json.dumps(data, ensure_ascii=False, indent=2),
        status=status_code,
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
            }, 400)
        
        # 使用LLM进行语法检查和修正
        prompt = f"""请对以下文本进行语法检查和修正，直接返回修正后的文本，不要添加任何解释或说明。

原文：
{text_content}"""
        
        corrected_text = generate_text(prompt, max_tokens=len(text_content) + 1000, temperature=0.1)
        
        return create_json_response({
            'raw': text_content,
            'new': corrected_text
        })
        
    except Exception as e:
        return create_json_response({
            'error': f'语法检查过程中出现错误: {str(e)}'
        }, 500)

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
            }, 400)
        
        # 获取润色类型（学术/正式），默认为学术
        polish_type = request_data.get('polish_type', 'academic')
        
        if polish_type == 'academic':
            prompt = f"""请对以下文本进行学术规范润色，要求：
1. 保持学术严谨性和客观性
2. 优化句式结构，提高可读性  
3. 确保术语使用准确
4. 符合学术写作规范
5. 保持原意不变

请直接返回润色后的文本，不要添加解释。

原文：
{text_content}"""
        else:  # formal
            prompt = f"""请对以下文本进行正式规范润色，要求：
1. 使用正式、专业的词汇和句式
2. 避免口语化表达
3. 确保逻辑清晰
4. 保持专业性
5. 符合正式文体要求

请直接返回润色后的文本，不要添加解释。

原文：
{text_content}"""
        
        polished_text = generate_text(prompt, max_tokens=len(text_content) + 1000, temperature=0.3)
        
        return create_json_response({
            'raw': text_content,
            'new': polished_text
        })
        
    except Exception as e:
        return create_json_response({
            'error': f'规范润色过程中出现错误: {str(e)}'
        }, 500)

@app.route('/api/translate', methods=['POST'])
@cross_origin()
def translate_api():
    """智能翻译API"""
    try:
        text_content, request_data = get_text_content()
        
        if not text_content:
            return create_json_response({
                'error': '请提供文本内容或上传文件'
            }, 400)
        
        # 限制输入长度
        if len(text_content) > 1000:
            return create_json_response({
                'error': '文本长度超过限制（1000字符），请分段处理'
            }, 400)
        
        # 获取翻译方向
        translate_direction = request_data.get('direction', 'auto')
        
        # 自动检测语言
        if translate_direction == 'auto':
            chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text_content))
            total_chars = len(text_content.replace(' ', '').replace('\n', ''))
            
            if total_chars > 0 and chinese_chars / total_chars > 0.3:
                translate_direction = 'cn_to_en'
            else:
                translate_direction = 'en_to_cn'
        
        # 构建更精确的prompt
        if translate_direction == 'cn_to_en':
            prompt = f"""Translate the following Chinese text to English. Only provide the translation, no explanations:

{text_content}

Translation:"""
        else:  # en_to_cn
            prompt = f"""请将以下英文翻译成中文，只需要提供翻译结果：

{text_content}

翻译："""
        
        # 使用更低的温度和更短的长度
        translated_text = generate_text(
            prompt, 
            max_tokens=len(text_content) + 200,  # 减少生成长度
            temperature=0.1  # 降低随机性
        )
        
        return create_json_response({
            'raw': text_content,
            'new': translated_text,
            'direction': translate_direction
        })
        
    except Exception as e:
        return create_json_response({
            'error': f'智能翻译过程中出现错误: {str(e)}'
        }, 500)

@app.route('/api/debug', methods=['POST'])
@cross_origin()
def debug_api():
    """调试API"""
    try:
        global pipe
        if pipe is None:
            pipe = initialize_model()
        
        # 获取请求数据
        data = get_request_data()
        test_prompt = data.get('prompt', 'Hello')
        
        print(f"调试测试，输入: {test_prompt}")
        
        # 测试基本生成
        try:
            # 最简单的生成测试
            result1 = pipe.generate(test_prompt, max_new_tokens=10)
            print(f"基本生成结果: {repr(result1)}")
            
            # 带配置的生成测试
            config = ov_genai.GenerationConfig()
            config.max_new_tokens = 20
            config.temperature = 0.1
            config.do_sample = False  # 使用贪婪搜索
            
            result2 = pipe.generate(test_prompt, config)
            print(f"配置生成结果: {repr(result2)}")
            
            # 探索pipe的方法
            methods = [attr for attr in dir(pipe) if not attr.startswith('_')]
            
            return create_json_response({
                'basic_generation': result1,
                'config_generation': result2,
                'available_methods': methods,
                'pipe_type': str(type(pipe))
            })
            
        except Exception as e:
            return create_json_response({
                'error': f'生成测试失败: {e}',
                'pipe_methods': [attr for attr in dir(pipe) if not attr.startswith('_')]
            })
            
    except Exception as e:
        return create_json_response({
            'error': f'调试失败: {e}'
        }, 500)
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
            }, 400)
        
        return create_json_response({
            'success': True,
            'text_content': text_content,
            'length': len(text_content)
        })
        
    except Exception as e:
        return create_json_response({
            'error': f'文本提取过程中出现错误: {str(e)}'
        }, 500)

# 健康检查API
@app.route('/api/health', methods=['GET'])
@cross_origin()
def health_check():
    """健康检查API，同时初始化模型"""
    try:
        model = initialize_model()
        return create_json_response({
            'status': 'healthy',
            'model_loaded': model is not None,
            'message': '服务正常运行，模型已加载'
        })
    except Exception as e:
        return create_json_response({
            'status': 'error',
            'model_loaded': False,
            'error': str(e)
        }, 500)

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

# 主页面
@app.route('/')
def index():
    return create_json_response({
        'message': '论文处理API服务',
        'endpoints': {
            'health': '/api/health',
            'grammar_check': '/api/grammar-check',
            'polish': '/api/polish', 
            'translate': '/api/translate',
            'extract_text': '/api/extract-text'
        },
        'supported_formats': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': app.config['MAX_CONTENT_LENGTH'] / (1024*1024)
    })

if __name__ == '__main__':
    # 确保上传目录存在
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    # 设置随机种子
    set_random_seed(1999)
    
    # 在启动时初始化模型
    print("正在启动服务并初始化模型...")
    try:
        initialize_model()
        print("模型预加载完成!")
    except Exception as e:
        print(f"模型预加载失败，将在首次请求时重试: {e}")
    
    app.run(debug=True, host='0.0.0.0', port=5000)