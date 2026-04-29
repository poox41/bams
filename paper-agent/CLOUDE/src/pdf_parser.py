"""PDF解析模块，使用MinerU API解析PDF为Markdown"""
import json
import logging
import time
import zipfile
from pathlib import Path
from typing import Dict, Any, Optional, Generator, Tuple
import requests
import io


def create_parse_task(pdf_url: str, token: str) -> Optional[str]:
    """创建MinerU解析任务
    
    Args:
        pdf_url: PDF文件的URL（需要可公开访问）
        token: MinerU API token
    
    Returns:
        任务ID，如果失败返回None
    """
    url = "https://mineru.net/api/v4/extract/task"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    data = {
        "url": pdf_url,
        "model_version": "vlm",
        "extra_formats": ["markdown"]
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        if result.get('code') == 0:
            task_id = result.get('data', {}).get('task_id')
            logging.info(f"Created parse task: {task_id}")
            return task_id
        else:
            logging.error(f"Failed to create task: {result.get('msg')}")
            return None
    except Exception as e:
        logging.error(f"Error creating parse task: {e}")
        return None


def get_task_status(task_id: str, token: str) -> Optional[Dict[str, Any]]:
    """查询任务状态
    
    Args:
        task_id: 任务ID
        token: MinerU API token
    
    Returns:
        任务状态信息，如果失败返回None
    """
    url = f"https://mineru.net/api/v4/extract/task/{task_id}"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        if result.get('code') == 0:
            return result.get('data')
        else:
            logging.error(f"Failed to get task status: {result.get('msg')}")
            return None
    except Exception as e:
        logging.error(f"Error getting task status: {e}")
        return None


def download_and_extract_markdown(zip_url: str) -> Optional[str]:
    """从MinerU返回的zip URL下载并提取Markdown内容
    
    Args:
        zip_url: MinerU返回的zip文件URL
    
    Returns:
        Markdown文本，如果失败返回None
    """
    try:
        # 下载zip文件
        response = requests.get(zip_url, timeout=300)
        response.raise_for_status()
        
        # 从内存中读取zip文件
        zip_data = io.BytesIO(response.content)
        
        with zipfile.ZipFile(zip_data, 'r') as zip_ref:
            # 查找markdown文件（通常在根目录或特定目录）
            markdown_files = [f for f in zip_ref.namelist() if f.endswith('.md')]
            
            if not markdown_files:
                logging.error("No markdown file found in zip")
                return None
            
            # 读取第一个markdown文件（通常只有一个）
            markdown_content = zip_ref.read(markdown_files[0]).decode('utf-8')
            logging.info(f"Extracted markdown from {markdown_files[0]}, length: {len(markdown_content)}")
            return markdown_content
            
    except Exception as e:
        logging.error(f"Error downloading and extracting markdown: {e}")
        return None


def apply_upload_urls(token: str, file_name: str, model_version: str = "vlm") -> Optional[Tuple[str, str]]:
    """申请文件上传链接
    
    Args:
        token: MinerU API token
        file_name: 文件名
        model_version: 模型版本，默认vlm
    
    Returns:
        (batch_id, upload_url) 元组，如果失败返回None
    """
    url = "https://mineru.net/api/v4/file-urls/batch"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    data = {
        "files": [{"name": file_name}],
        "model_version": model_version
        # 注意：markdown和json是默认导出格式，不需要在extra_formats中指定
        # extra_formats只支持docx、html、latex三种格式
    }
    
    try:
        print(f"[MinerU] 正在申请文件上传链接，文件名: {file_name}")
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        if result.get('code') == 0:
            batch_id = result.get('data', {}).get('batch_id')
            file_urls = result.get('data', {}).get('file_urls', [])
            if file_urls:
                upload_url = file_urls[0]
                print(f"[MinerU] 上传链接申请成功，batch_id: {batch_id}")
                logging.info(f"Applied upload URL for {file_name}, batch_id: {batch_id}")
                return batch_id, upload_url
            else:
                logging.error("No upload URL in response")
                print("[MinerU] 错误：响应中未找到上传链接")
                return None
        else:
            logging.error(f"Failed to apply upload URL: {result.get('msg')}")
            print(f"[MinerU] 申请上传链接失败: {result.get('msg')}")
            return None
    except Exception as e:
        logging.error(f"Error applying upload URL: {e}")
        print(f"[MinerU] 申请上传链接时出错: {e}")
        return None


def upload_file_to_url(file_path: Path, upload_url: str) -> bool:
    """将文件上传到指定的URL
    
    Args:
        file_path: 本地文件路径
        upload_url: 上传URL
    
    Returns:
        是否上传成功
    """
    try:
        print(f"[MinerU] 正在上传文件到: {upload_url}")
        with open(file_path, 'rb') as f:
            response = requests.put(upload_url, data=f, timeout=300)
            response.raise_for_status()
            print(f"[MinerU] 文件上传成功")
            logging.info(f"File uploaded successfully to {upload_url}")
            return True
    except Exception as e:
        logging.error(f"Error uploading file: {e}")
        print(f"[MinerU] 文件上传失败: {e}")
        return False


def get_batch_status(batch_id: str, token: str) -> Optional[Dict[str, Any]]:
    """批量查询提取任务的进度和结果
    
    Args:
        batch_id: 批量任务ID
        token: MinerU API token
    
    Returns:
        批量任务结果信息，如果失败返回None
        返回格式: {
            "batch_id": "...",
            "extract_result": [
                {
                    "file_name": "...",
                    "state": "done|running|pending|failed|waiting-file|converting",
                    "full_zip_url": "...",  # 完成时才有
                    "err_msg": "...",  # 失败时才有
                    "extract_progress": {  # running时才有
                        "extracted_pages": 1,
                        "total_pages": 2,
                        "start_time": "..."
                    }
                }
            ]
        }
    """
    url = f"https://mineru.net/api/v4/extract-results/batch/{batch_id}"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        if result.get('code') == 0:
            return result.get('data')
        else:
            logging.error(f"Failed to get batch status: {result.get('msg')}")
            return None
    except Exception as e:
        logging.error(f"Error getting batch status: {e}")
        return None


def parse_pdf_with_mineru_stream(pdf_path: Path, token: str, max_retries: int = 100, retry_interval: int = 3) -> Generator[Tuple[str, str], None, Optional[str]]:
    """使用MinerU API解析PDF文件为Markdown（流式版本，实时yield进度）
    
    注意：内部使用批量接口，但对外表现为单个文件上传
    
    Args:
        pdf_path: PDF文件路径
        token: MinerU API token
        max_retries: 最大重试次数（轮询任务状态）
        retry_interval: 重试间隔（秒）
    
    Yields:
        (status_message, progress_message) 元组 - 进度更新
        ("__SUCCESS__", markdown_text) - 成功时返回结果
        ("__FINAL__", error_message) - 失败时返回错误信息
    
    Returns:
        Markdown文本，如果失败返回None
    """
    # 第一步：申请上传链接（使用批量接口，但只申请一个文件）
    yield "📤 正在申请上传链接...", "准备文件上传..."
    print("[MinerU] 开始解析流程")
    upload_result = apply_upload_urls(token, pdf_path.name)
    if not upload_result:
        yield ("__FINAL__", "申请上传链接失败")
        return None
    batch_id, upload_url = upload_result
    
    # 第二步：上传文件
    yield "📤 正在上传文件...", "上传文件到解析服务..."
    if not upload_file_to_url(pdf_path, upload_url):
        yield ("__FINAL__", "文件上传失败")
        return None
    
    # 第三步：使用批量接口轮询进度和结果
    yield "📖 正在解析文档...", "等待解析任务开始..."
    print("[MinerU] 文件上传完成，开始轮询任务状态...")
    
    for i in range(max_retries):
        status_data = get_batch_status(batch_id, token)
        if not status_data:
            time.sleep(retry_interval)
            continue
        
        # 获取extract_result数组（虽然只有一个文件，但仍然是数组格式）
        extract_results = status_data.get('extract_result', [])
        if not extract_results:
            # 任务还未创建，继续等待
            time.sleep(retry_interval)
            continue
        
        # 获取第一个（也是唯一一个）文件的结果
        result_info = extract_results[0]
        state = result_info.get('state')
        
        if state == 'done':
            # 任务完成，下载结果
            print("[MinerU] 任务完成，正在下载结果...")
            yield "📖 正在解析文档...", "解析完成，正在下载结果..."
            zip_url = result_info.get('full_zip_url')
            if not zip_url:
                logging.error("No zip URL in completed task")
                print("[MinerU] 错误：任务完成但未找到下载链接")
                yield ("__FINAL__", "解析完成但未找到下载链接")
                return None
            print("[MinerU] 正在提取Markdown内容...")
            yield "📖 正在解析文档...", "正在提取解析结果..."
            result = download_and_extract_markdown(zip_url)
            if result:
                print(f"[MinerU] 成功提取Markdown内容，长度: {len(result)} 字符")
                yield "✅ 文档解析完成", f"成功解析文档内容"
                # 返回结果（通过特殊标记）
                yield ("__SUCCESS__", result)  # 使用特殊标记表示成功并携带结果
                return result
            else:
                print("[MinerU] 提取Markdown内容失败")
                yield ("__FINAL__", "提取解析结果失败")
                return None
        
        elif state == 'failed':
            err_msg = result_info.get('err_msg', 'Unknown error')
            logging.error(f"Task failed: {err_msg}")
            print(f"[MinerU] 任务失败: {err_msg}")
            yield ("__FINAL__", "解析任务失败")
            return None
        
        elif state in ['waiting-file', 'pending', 'running', 'converting']:
            # 任务进行中，继续等待
            progress = result_info.get('extract_progress', {})
            extracted = progress.get('extracted_pages', 0)
            total = progress.get('total_pages', 0)
            start_time = progress.get('start_time', '')
            
            # 构建进度消息（用户友好，优先显示页数）
            if total > 0:
                progress_msg = f"已解析 {extracted}/{total} 页"
                # 控制台输出更详细的信息
                print(f"[MinerU进度] 状态: {state}, 页数: {extracted}/{total}" + (f", 开始时间: {start_time}" if start_time else ""))
            elif state == 'waiting-file':
                progress_msg = "等待文件处理..."
                print(f"[MinerU进度] 状态: {state}, 等待文件上传完成...")
            elif state == 'pending':
                progress_msg = "排队中..."
                print(f"[MinerU进度] 状态: {state}, 等待解析任务开始...")
            elif state == 'converting':
                progress_msg = "格式转换中..."
                print(f"[MinerU进度] 状态: {state}, 正在转换文件格式...")
            else:
                progress_msg = "正在处理..."
                print(f"[MinerU进度] 状态: {state}")
            
            logging.info(f"Task {state}: {extracted}/{total} pages extracted" if total > 0 else f"Task {state}")
            yield "📖 正在解析文档...", progress_msg
            time.sleep(retry_interval)
        else:
            logging.warning(f"Unknown task state: {state}")
            time.sleep(retry_interval)
    
    logging.error(f"Task timeout after {max_retries * retry_interval} seconds")
    print(f"[MinerU] 任务超时（{max_retries * retry_interval}秒）")
    yield ("__FINAL__", "解析任务超时")
    return None


def parse_pdf_with_mineru(pdf_url: str, token: str, max_retries: int = 60, retry_interval: int = 3) -> Optional[str]:
    """使用MinerU API解析PDF文件为Markdown（完整流程）
    
    Args:
        pdf_url: PDF文件的URL（需要可公开访问）
        token: MinerU API token
        max_retries: 最大重试次数（轮询任务状态）
        retry_interval: 重试间隔（秒）
    
    Returns:
        Markdown文本，如果失败返回None
    """
    # 创建解析任务
    task_id = create_parse_task(pdf_url, token)
    if not task_id:
        return None
    
    # 轮询任务状态
    for i in range(max_retries):
        status_data = get_task_status(task_id, token)
        if not status_data:
            time.sleep(retry_interval)
            continue
        
        state = status_data.get('state')
        
        if state == 'done':
            # 任务完成，下载结果
            print("[MinerU] 任务完成，正在下载结果...")
            zip_url = status_data.get('full_zip_url')
            if not zip_url:
                logging.error("No zip URL in completed task")
                print("[MinerU] 错误：任务完成但未找到下载链接")
                return None
            print("[MinerU] 正在提取Markdown内容...")
            result = download_and_extract_markdown(zip_url)
            if result:
                print(f"[MinerU] 成功提取Markdown内容，长度: {len(result)} 字符")
            else:
                print("[MinerU] 提取Markdown内容失败")
            return result
        
        elif state == 'failed':
            err_msg = status_data.get('err_msg', 'Unknown error')
            logging.error(f"Task failed: {err_msg}")
            print(f"[MinerU] 任务失败: {err_msg}")
            return None
        
        elif state in ['pending', 'running', 'converting']:
            # 任务进行中，继续等待
            progress = status_data.get('extract_progress', {})
            extracted = progress.get('extracted_pages', 0)
            total = progress.get('total_pages', 0)
            start_time = progress.get('start_time', '')
            logging.info(f"Task {state}: {extracted}/{total} pages extracted")
            print(f"[MinerU进度] 状态: {state}, 已解析: {extracted}/{total} 页" + (f", 开始时间: {start_time}" if start_time else ""))
            time.sleep(retry_interval)
        else:
            logging.warning(f"Unknown task state: {state}")
            time.sleep(retry_interval)
    
    logging.error(f"Task timeout after {max_retries * retry_interval} seconds")
    print(f"[MinerU] 任务超时（{max_retries * retry_interval}秒）")
    return None
