"""处理用户上传的PDF文件"""
import json
import logging
import shutil
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, Generator

# 尝试导入PyMuPDF（推荐）
try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

# 兼容直接脚本运行与包运行
try:
    from .pdf_parser import parse_pdf_with_mineru
    from .llm_chunk_rel import call_llm_on_file, write_file_jsonl, detect_language
except Exception:
    from pdf_parser import parse_pdf_with_mineru
    from llm_chunk_rel import call_llm_on_file, write_file_jsonl, detect_language


def get_extra_dirs() -> Tuple[Path, Path]:
    """获取extra目录路径（硬编码）
    
    Returns:
        (input_dir, chunks_dir) 元组
    """
    # 运行目录是src，需要回到上一级
    current_dir = Path(__file__).parent
    if current_dir.name == 'src':
        base_dir = current_dir.parent
    else:
        base_dir = Path('.')
    
    input_dir = base_dir / 'extra_input' / 'lunwen'
    chunks_dir = base_dir / 'extra_chunks' / 'lunwen'
    
    return input_dir, chunks_dir


def count_pdf_pages(pdf_path: Path) -> int:
    """计算PDF页数（使用PyMuPDF）"""
    if not PYMUPDF_AVAILABLE:
        logging.warning("PyMuPDF not available, cannot count PDF pages")
        return 0
    try:
        doc = fitz.open(str(pdf_path))
        page_count = len(doc)
        doc.close()
        return page_count
    except Exception as e:
        logging.error(f"Error counting PDF pages: {e}")
        return 0


def manage_extra_files(max_files: int = 10):
    """管理extra_input目录，保持最多max_files个文件
    
    Args:
        max_files: 最大文件数量
    """
    input_dir, _ = get_extra_dirs()
    
    if not input_dir.exists():
        return
    
    # 获取所有PDF文件，按修改时间排序
    pdf_files = sorted(input_dir.glob('*.pdf'), key=lambda p: p.stat().st_mtime)
    
    # 如果超过最大数量，删除最旧的文件
    if len(pdf_files) > max_files:
        files_to_delete = pdf_files[:-max_files]
        for pdf_file in files_to_delete:
            try:
                # 同时删除对应的chunk文件
                chunks_dir, _ = get_extra_dirs()
                _, chunks_dir = get_extra_dirs()
                chunk_file = chunks_dir / f"{pdf_file.stem}.jsonl"
                if chunk_file.exists():
                    chunk_file.unlink()
                    logging.info(f"Deleted chunk file: {chunk_file}")
                
                pdf_file.unlink()
                logging.info(f"Deleted old PDF file: {pdf_file}")
            except Exception as e:
                logging.error(f"Error deleting file {pdf_file}: {e}")


def process_uploaded_pdf_stream(pdf_path: Path, mineru_token: str, cfg: Dict[str, Any]) -> Generator[Tuple[str, str], None, Tuple[bool, str]]:
    """处理上传的PDF文件（流式版本，实时yield进度）
    
    Args:
        pdf_path: PDF文件路径
        mineru_token: MinerU API token
        cfg: 配置字典
    
    Yields:
        (status_message, progress_message) 元组 - 进度更新
    
    Returns:
        (success, message) 元组 - 最终结果
    """
    try:
        logging.info(f"开始处理上传的PDF文件: {pdf_path.name}")
        input_dir, chunks_dir = get_extra_dirs()
        
        # 确保目录存在
        input_dir.mkdir(parents=True, exist_ok=True)
        chunks_dir.mkdir(parents=True, exist_ok=True)
        logging.debug(f"输入目录: {input_dir}, 输出目录: {chunks_dir}")
        
        # 检查文件大小（5MB限制）
        yield "📋 正在检查文件...", "验证文件格式和大小..."
        file_size_mb = pdf_path.stat().st_size / (1024 * 1024)
        logging.info(f"PDF文件大小: {file_size_mb:.2f}MB")
        if file_size_mb >= 5:
            logging.warning(f"文件大小超过限制: {file_size_mb:.2f}MB >= 5MB")
            yield ("__FINAL__", f"文件大小超过5MB限制（当前：{file_size_mb:.2f}MB）")
            return False, f"文件大小超过5MB限制（当前：{file_size_mb:.2f}MB）"
        
        # 检查页数（20页限制）
        yield "📄 正在统计页数...", "分析文档结构..."
        logging.info("正在统计PDF页数...")
        page_count = count_pdf_pages(pdf_path)
        logging.info(f"PDF页数: {page_count}")
        if page_count > 20:
            logging.warning(f"文件页数超过限制: {page_count}页 > 20页")
            yield ("__FINAL__", f"文件页数超过20页限制（当前：{page_count}页）")
            return False, f"文件页数超过20页限制（当前：{page_count}页）"
        if page_count == 0:
            logging.error("无法读取PDF文件页数")
            yield ("__FINAL__", "无法读取文档，请确认文件格式正确")
            return False, "无法读取文档，请确认文件格式正确"
        
        # 管理文件数量
        yield "🗂️ 正在管理文件...", "检查存储空间..."
        logging.info("检查并管理文件数量...")
        manage_extra_files(max_files=10)
        
        # 保存PDF文件到extra_input/lunwen
        yield "💾 正在保存文件...", "保存文档到系统..."
        target_pdf_path = input_dir / pdf_path.name
        logging.info(f"保存PDF文件到: {target_pdf_path}")
        shutil.copy2(pdf_path, target_pdf_path)
        logging.info(f"PDF文件已保存: {target_pdf_path}")
        
        # 解析PDF为文本
        markdown_text = None
        
        # 如果配置了MinerU token，优先尝试使用MinerU API
        if mineru_token and mineru_token.strip():
            yield "📖 正在解析文档...", "使用在线解析服务..."
            logging.info("尝试使用MinerU API解析PDF")
            try:
                # 使用MinerU批量上传接口解析PDF（流式版本）
                # 注意：内部使用批量接口，但对外表现为单个文件上传
                from pdf_parser import parse_pdf_with_mineru_stream
                gen = parse_pdf_with_mineru_stream(target_pdf_path, mineru_token)
                
                mineru_success = False
                for status_msg, progress_msg in gen:
                    if status_msg == "__SUCCESS__":
                        # 成功，progress_msg就是markdown文本
                        markdown_text = progress_msg
                        mineru_success = True
                        logging.info("MinerU API解析成功")
                        break
                    elif status_msg == "__FINAL__":
                        # 失败，使用fallback
                        logging.warning(f"MinerU API解析失败: {progress_msg}，将使用本地解析")
                        markdown_text = None
                        break
                    else:
                        # 实时更新进度
                        yield status_msg, progress_msg
                
                if not mineru_success:
                    markdown_text = None
            except Exception as e:
                logging.error(f"MinerU API调用失败: {e}", exc_info=True)
                print(f"[MinerU] 调用失败: {e}")
                markdown_text = None
        
        # 如果MinerU未使用或失败，使用PyMuPDF作为fallback
        if markdown_text is None:
            if not PYMUPDF_AVAILABLE:
                logging.error("PyMuPDF库未安装，无法解析PDF")
                yield ("__FINAL__", "文档处理功能暂时不可用，请联系管理员")
                return False, "文档处理功能暂时不可用，请联系管理员"
            
            # 使用PyMuPDF解析PDF为文本（带进度更新）
            yield "📖 正在解析文档...", f"开始解析 {page_count} 页内容..."
            logging.info("开始使用PyMuPDF解析PDF文档内容...")
            try:
                doc = fitz.open(str(target_pdf_path))
                total_pages = len(doc)
                logging.info(f"PDF文档总页数: {total_pages}")
                
                markdown_text = ""
                extracted_pages = 0
                
                # 动画字符
                animation_chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
                anim_idx = 0
                
                for page_num in range(total_pages):
                    # 更新进度（每页都更新）
                    anim_char = animation_chars[anim_idx % len(animation_chars)]
                    anim_idx += 1
                    progress_text = f"{anim_char} 正在解析第 {page_num + 1}/{total_pages} 页..."
                    yield "📖 正在解析文档...", progress_text
                    
                    page = doc[page_num]
                    text = page.get_text()
                    if text.strip():  # 只添加非空页面
                        markdown_text += f"\n\n## 第 {page_num + 1} 页\n\n{text}\n"
                        extracted_pages += 1
                    else:
                        logging.debug(f"第 {page_num + 1} 页为空，跳过")
                
                doc.close()
                
                yield "✅ 文档解析完成", f"成功提取 {extracted_pages}/{total_pages} 页内容"
                logging.info(f"PDF解析完成，提取了 {extracted_pages}/{total_pages} 页文本内容，总字符数: {len(markdown_text)}")
            except Exception as e:
                logging.error(f"PDF解析失败: {e}", exc_info=True)
                yield ("__FINAL__", "文档解析失败，请确认文件格式正确或稍后重试")
                return False, "文档解析失败，请确认文件格式正确或稍后重试"
        
        # 验证解析结果
        if not markdown_text or not markdown_text.strip():
            logging.warning("PDF文件无法提取文本内容，可能是扫描版PDF")
            yield ("__FINAL__", "无法从文档中提取文本内容，可能是扫描版文档。请上传包含可复制文本的PDF文件。")
            return False, "无法从文档中提取文本内容，可能是扫描版文档。请上传包含可复制文本的PDF文件。"
        
        # 使用LLM处理文档（添加更明显的提示）
        yield "🤖 正在处理文档...", "分析文档内容...\n\n⏳ 此步骤需要1-2分钟，请耐心等待..."
        logging.info("开始使用LLM处理文档...")
        
        # 注意：call_llm_on_file是同步的，会阻塞较长时间
        # 为了确保前端能收到进度更新，我们在调用前后都yield
        result = call_llm_on_file(
            filename=target_pdf_path.name,
            text=markdown_text,
            cfg=cfg,
            virtual_chunk_enabled=False,
            source_file_path=str(target_pdf_path.resolve())
        )
        
        # 处理完成后立即更新进度
        yield "🤖 正在处理文档...", "文档分析完成，正在整理结果..."
        
        summary = result.get('summary', {})
        if not summary:
            logging.error("LLM处理文档失败，返回结果为空")
            yield ("__FINAL__", "文档分析失败，请稍后重试")
            return False, "文档分析失败，请稍后重试"
        
        paper_title = summary.get('title', '未知标题')
        logging.info(f"文档处理成功，论文标题: {paper_title}")
        
        # 检测语言
        yield "🌐 正在检测语言...", "分析文档语言..."
        detected_language = detect_language(markdown_text)
        logging.info(f"检测到的文档语言: {detected_language}")
        summary['standard'] = 'lunwen'
        summary['language'] = detected_language
        summary['source_file'] = target_pdf_path.name
        
        # 写入chunk文件（使用标题作为文件名）
        yield "💾 正在保存结果...", "保存处理结果..."
        logging.info(f"保存摘要到chunk文件，目录: {chunks_dir}")
        write_file_jsonl(chunks_dir, target_pdf_path.stem, summary)
        logging.info(f"PDF处理完成: {paper_title}")
        
        # 最终结果通过yield返回（使用特殊标记）
        yield ("__FINAL__", f"成功处理文档：{paper_title}")
        return True, f"成功处理文档：{paper_title}"
        
    except Exception as e:
        logging.error(f"Error processing uploaded PDF: {e}")
        import traceback
        logging.error(traceback.format_exc())
        yield ("__FINAL__", "处理文件时发生错误，请检查文件格式或稍后重试")
        return False, "处理文件时发生错误，请检查文件格式或稍后重试"

