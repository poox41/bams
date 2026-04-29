import argparse
import os
from pathlib import Path
from typing import Dict, Any, Generator, List, Tuple
import time
import threading
import queue

import gradio as gr
import yaml

# 兼容直接脚本运行与包运行
try:
    from .chat_bot import chat_answer, chat_answer_stream, chat_answer_agent, chat_answer_agent_stream, paper_retrieval_answer_stream, MULTI_STANDARD_ENABLED  # python -m src.web_app
    from .upload_handler import process_uploaded_pdf_stream, get_extra_dirs
except Exception:  # noqa: BLE001
    from chat_bot import chat_answer, chat_answer_stream, chat_answer_agent, chat_answer_agent_stream, paper_retrieval_answer_stream, MULTI_STANDARD_ENABLED  # python web_app.py
    from upload_handler import process_uploaded_pdf_stream, get_extra_dirs


def read_config(path: str) -> Dict[str, Any]:
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def build_ui(cfg_path: str):
    cfg = read_config(cfg_path)

    def create_agent_status_html(steps: List[Tuple[str, str, str, str]] = None, planning: bool = False) -> str:
        """创建Agent执行状态的HTML
        steps: [(status, title, description, detail), ...]
        status: 'pending' | 'running' | 'completed'
        planning: 是否显示规划中状态
        """
        if planning:
            # 显示规划中的动画
            html = """
        <style>
                            .planning-container {
                background: var(--bg-secondary, #f8fafc);
                border-radius: 12px;
                padding: 16px;
                box-shadow: var(--shadow-sm, 0 1px 3px rgba(0, 0, 0, 0.1));
                text-align: center;
                border: 1px solid var(--border-color, #e5e7eb);
            }
                .planning-icon {
                    display: inline-block;
                    width: 40px;
                    height: 40px;
                    margin: 0 auto 12px;
                    position: relative;
                }
                .planning-icon::before {
                    content: '';
                    position: absolute;
                    width: 100%;
                    height: 100%;
                    border: 3px solid var(--border-color, #e5e7eb);
                    border-radius: 50%;
                    border-top-color: var(--accent-primary, #6366f1);
                    animation: planning-spin 1s linear infinite;
                }
                @keyframes planning-spin {
                    to { transform: rotate(360deg); }
                }
                .planning-text {
                    color: var(--text-secondary, #4b5563);
                    font-size: 14px;
                    font-weight: 500;
                }
                .planning-dots {
                    display: inline-flex;
                    gap: 3px;
                    margin-left: 6px;
                }
                .planning-dots span {
                    width: 4px;
                    height: 4px;
                    background: var(--accent-primary, #6366f1);
                    border-radius: 50%;
                    animation: planning-bounce 1.4s ease-in-out infinite;
                }
                .planning-dots span:nth-child(1) { animation-delay: -0.32s; }
                .planning-dots span:nth-child(2) { animation-delay: -0.16s; }
                .planning-dots span:nth-child(3) { animation-delay: 0; }
                @keyframes planning-bounce {
                    0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
                    40% { transform: scale(1); opacity: 1; }
                }
            </style>
            <div class="planning-container">
                <div class="planning-icon"></div>
                <div class="planning-text">
                    AI Agent 正在规划处理步骤
                    <span class="planning-dots">
                        <span></span><span></span><span></span>
                    </span>
                </div>
            </div>
            """
            return html
        
        if not steps:
            # 默认等待状态
            html = """
            <style>
                .agent-waiting {
                    background: var(--bg-secondary, #f8fafc);
                    border-radius: 12px;
                    padding: 16px;
                    text-align: center;
                    color: var(--text-secondary, #6b7280);
                    font-size: 14px;
                    border: 1px solid var(--border-color, #e5e7eb);
                }
            </style>
            <div class="agent-waiting">
                🤖 AI Agent 准备就绪，等待您的指令...
            </div>
            """
            return html
            
        html = """
        <style>
            .agent-container {
                background: var(--bg-secondary, #f8fafc);
                border-radius: 12px;
                padding: 16px;
                box-shadow: var(--shadow-sm, 0 1px 3px rgba(0, 0, 0, 0.1));
            }
            .agent-header {
                display: flex;
                align-items: center;
                gap: 8px;
                margin-bottom: 12px;
                padding-bottom: 12px;
                border-bottom: 1px solid var(--border-color, #e5e7eb);
            }
            .agent-title {
                font-size: 14px;
                font-weight: 600;
                color: var(--text-primary, #1f2937);
                margin: 0;
            }
            .step-item {
                background: var(--bg-primary, white);
                border-radius: 8px;
                padding: 10px 14px;
                margin: 6px 0;
                border: 1.5px solid var(--border-color, #e5e7eb);
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                position: relative;
                overflow: hidden;
                animation: stepFadeIn 0.3s ease-out;
            }
            @keyframes stepFadeIn {
                from {
                    opacity: 0;
                    transform: translateX(-20px);
                }
                to {
                    opacity: 1;
                    transform: translateX(0);
                }
            }
            .step-item.running {
                border-color: var(--accent-primary, #6366f1);
                background: linear-gradient(135deg, var(--accent-bg, #eef2ff) 0%, rgba(99, 102, 241, 0.1) 100%);
                box-shadow: 0 2px 8px rgba(99, 102, 241, 0.15);
            }
            .step-item.completed {
                border-color: var(--success-color, #10b981);
                background: var(--success-bg, #f0fdf4);
            }
            .step-header {
                display: flex;
                align-items: center;
                gap: 10px;
            }
            .step-icon-wrapper {
                position: relative;
                width: 24px;
                height: 24px;
                flex-shrink: 0;
            }
            .step-icon {
                width: 24px;
                height: 24px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 12px;
                font-weight: 600;
                position: relative;
                z-index: 2;
                transition: all 0.3s ease;
            }
            .step-icon.pending {
                background: var(--bg-tertiary, #f3f4f6);
                color: var(--text-muted, #9ca3af);
                border: 1.5px solid var(--border-color, #e5e7eb);
            }
            .step-icon.running {
                background: var(--accent-primary, #6366f1);
                color: white;
                border: 1.5px solid var(--accent-primary, #6366f1);
            }
            .step-icon.completed {
                background: var(--success-color, #10b981);
                color: white;
                border: 1.5px solid var(--success-color, #10b981);
                animation: checkmark 0.5s ease-out;
            }
            .step-icon.error {
                background: #ef4444;
                color: white;
                border: 1.5px solid #ef4444;
            }
            .step-icon.cancelled {
                background: var(--text-muted, #9ca3af);
                color: white;
                border: 1.5px solid var(--text-muted, #9ca3af);
            }
            .step-item.error {
                border-color: #ef4444;
                background: #fef2f2;
            }
            .step-item.cancelled {
                border-color: var(--text-muted, #9ca3af);
                background: var(--bg-tertiary, #f3f4f6);
            }
            
            /* 黑暗模式下的Agent状态显示 */
            .dark .agent-container {
                background: var(--bg-secondary);
                color: var(--text-primary);
            }
            .dark .agent-title {
                color: var(--text-primary);
            }
            .dark .step-item {
                background: var(--bg-primary);
                border-color: var(--border-color);
            }
            .dark .step-item.running {
                background: linear-gradient(135deg, var(--accent-bg) 0%, rgba(129, 140, 248, 0.2) 100%);
            }
            .dark .step-item.completed {
                background: rgba(16, 185, 129, 0.1);
            }
            .dark .step-item.error {
                background: rgba(239, 68, 68, 0.1);
            }
            .dark .step-item.cancelled {
                background: var(--bg-tertiary);
            }
            .dark .step-title {
                color: var(--text-primary);
            }
            .dark .step-desc {
                color: var(--text-secondary);
            }
            @keyframes checkmark {
                0% { transform: scale(0) rotate(45deg); }
                50% { transform: scale(1.2) rotate(45deg); }
                100% { transform: scale(1) rotate(0); }
            }
            
            /* 旋转圆圈效果 */
            .spinner {
                position: absolute;
                width: 28px;
                height: 28px;
                top: -2px;
                left: -2px;
                border: 2px solid transparent;
                border-top-color: var(--accent-primary, #6366f1);
                border-radius: 50%;
                animation: spin 1s linear infinite;
                opacity: 0;
                transition: opacity 0.3s;
            }
            .step-icon.running ~ .spinner {
                opacity: 1;
            }
            @keyframes spin {
                to { transform: rotate(360deg); }
            }
            
            .step-content {
                flex: 1;
                min-width: 0;
            }
            .step-title {
                font-weight: 600;
                font-size: 13px;
                color: var(--text-primary, #1f2937);
                margin: 0 0 2px 0;
            }
            .step-desc {
                color: var(--text-secondary, #6b7280);
                font-size: 12px;
                margin: 0;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
            }
            
            /* 精简的思考动画 */
            .thinking-dots {
                display: inline-flex;
                gap: 2px;
                margin-left: 4px;
            }
            .thinking-dots span {
                width: 3px;
                height: 3px;
                background: var(--accent-primary, #6366f1);
                border-radius: 50%;
                animation: bounce 1.4s ease-in-out infinite;
            }
            .thinking-dots span:nth-child(1) { animation-delay: -0.32s; }
            .thinking-dots span:nth-child(2) { animation-delay: -0.16s; }
            .thinking-dots span:nth-child(3) { animation-delay: 0; }
            @keyframes bounce {
                0%, 80%, 100% {
                    transform: scale(0.8);
                    opacity: 0.5;
                }
                40% {
                    transform: scale(1);
                    opacity: 1;
                }
            }
        </style>
        <div class="agent-container">
            <div class="agent-header">
                <span style="font-size: 18px;">🤖</span>
                <h3 class="agent-title">Agent 执行计划</h3>
            </div>
        """
        
        icons = {
            'pending': '○',
            'running': '◐',
            'completed': '✓',
            'error': '✗',
            'cancelled': '⊘'
        }
        
        for i, (status, title, desc, detail) in enumerate(steps):
            thinking_animation = '<span class="thinking-dots"><span></span><span></span><span></span></span>' if status == 'running' else ''
            
            # 为步骤添加延迟动画
            animation_delay = f"animation-delay: {i * 0.1}s;" if status != 'pending' else ""
            
            html += f"""
            <div class="step-item {status}" style="{animation_delay}">
                <div class="step-header">
                    <div class="step-icon-wrapper">
                        <div class="step-icon {status}">{icons[status]}</div>
                        <div class="spinner"></div>
                    </div>
                    <div class="step-content">
                        <h4 class="step-title">{title}</h4>
                        <p class="step-desc" title="{desc}">{desc}{thinking_animation}</p>
                    </div>
                </div>
            </div>
            """
        
        html += "</div>"
        return html

    def process_with_animation(question: str, mode: str = "traditional", selected_standards = None):
        """处理问题并返回动画状态和最终答案（使用两阶段论文检索模式）"""
        # 创建禁用状态的按钮
        disabled_submit = gr.Button("🚀 开始检索", variant="primary", interactive=False)
        enabled_submit = gr.Button("🚀 开始检索", variant="primary", interactive=True)
        
        if not question or not question.strip():
            yield create_agent_status_html(), "### ⚠️ 请输入您的问题\n\n我需要您提供一个具体的论文检索问题才能开始检索。", enabled_submit
            return
        
        # 确保 selected_standards 是列表类型
        if selected_standards is None:
            selected_standards = []
        elif isinstance(selected_standards, str):
            selected_standards = [selected_standards]
        elif not isinstance(selected_standards, list):
            selected_standards = list(selected_standards) if selected_standards else []
        
        # 创建队列用于线程间通信
        result_queue = queue.Queue()
        stream_queue = queue.Queue()
        error_queue = queue.Queue()
        
        # 输出模式信息（隐藏技术细节）
        mode_info = ""
        
        # 后台线程执行实际查询
        def background_query():
            try:
                # 使用新的两阶段论文检索模式
                accumulated = ""
                standard = selected_standards[0] if selected_standards else None
                for chunk in paper_retrieval_answer_stream(cfg, question.strip(), standard):
                    accumulated += chunk
                    stream_queue.put(chunk)
                result_queue.put(accumulated)
            except Exception as e:
                error_queue.put(e)
            finally:
                # 发送结束信号
                stream_queue.put(None)
        
        # 启动后台查询线程
        query_thread = threading.Thread(target=background_query)
        query_thread.start()
        
        # 初始状态：等待开始（两个阶段）
        yield create_agent_status_html([
            ('pending', '第一阶段：检索论文', '等待开始', ''),
            ('pending', '第二阶段：详细分析', '等待开始', '')
        ]), "### 📚 正在准备检索...\n\n系统正在准备检索流程...", disabled_submit
        
        # 开始流式输出处理，根据实际内容更新状态
        real_chunks = []  # 存储真实的流式数据
        real_stream_finished = False
        virtual_buffer = ""  # 虚拟流式输出的缓冲区
        virtual_index = 0  # 当前虚拟流式输出的位置
        early_exit = False  # 是否提前退出（第一阶段无结果）
        
        # 状态跟踪（对应RPC的两个阶段）
        stage1_started = False  # 第一阶段是否已开始（检索论文）
        stage1_completed = False  # 第一阶段是否已完成（找到论文列表）
        stage2_started = False  # 第二阶段是否已开始（详细分析）
        stage2_completed = False  # 第二阶段是否已完成（生成回答）
        
        while True:
            # 尝试获取真实流式数据
            try:
                chunk = stream_queue.get_nowait()
                if chunk is None:  # 结束信号
                    real_stream_finished = True
                else:
                    real_chunks.append(chunk)
            except queue.Empty:
                pass
            
            # 虚拟流式输出逻辑
            if real_chunks and virtual_index < len(real_chunks):
                # 有待输出的真实数据
                chunk = real_chunks[virtual_index]
                virtual_buffer += chunk
                virtual_index += 1
                
                # 根据实际内容检测状态变化（对应RPC的两个阶段）
                has_stage1_start = "📚 正在检索论文" in virtual_buffer  # 第一阶段开始
                has_stage1_complete = "✅ 找到以下相关论文：" in virtual_buffer  # 第一阶段完成（找到论文列表）
                has_stage2_start = "📊 正在详细分析" in virtual_buffer  # 第二阶段开始
                has_stage2_complete = "✍️ 正在生成回答" in virtual_buffer or "正在生成回答" in virtual_buffer  # 第二阶段完成（开始生成回答）
                
                # 检测第一阶段是否无结果（需要提前退出）
                has_apology = "抱歉" in virtual_buffer and ("没有找到" in virtual_buffer or "没有论文" in virtual_buffer or "无法回答" in virtual_buffer)
                
                # 更新状态标志（对应RPC的两个阶段）
                if has_stage1_start and not stage1_started:
                    stage1_started = True
                if has_stage1_complete and not stage1_completed:
                    stage1_completed = True
                if has_stage2_start and not stage2_started:
                    stage2_started = True
                if has_stage2_complete and not stage2_completed:
                    stage2_completed = True
                
                # 检查第一阶段是否无结果（需要提前退出）
                # 如果检测到抱歉消息，说明第一阶段无结果，提前退出
                if has_apology:
                    early_exit = True
                    # 第一阶段已完成但无结果，第二阶段取消
                    yield create_agent_status_html([
                        ('completed', '第一阶段：检索论文', '检索完成（无结果）', ''),
                        ('cancelled', '第二阶段：详细分析', '已取消', '')
                    ]), virtual_buffer, enabled_submit
                    break
                
                # 如果第一阶段完成（找到论文列表），检查是否有实际论文
                if has_stage1_complete and not has_stage2_start:
                    # 提取论文列表部分（从"✅ 找到以下相关论文："到"📊 正在详细分析"或结尾）
                    list_start = virtual_buffer.find("✅ 找到以下相关论文：")
                    list_end = virtual_buffer.find("📊 正在详细分析", list_start)
                    if list_end == -1:
                        list_end = len(virtual_buffer)
                    paper_list_section = virtual_buffer[list_start:list_end]
                    # 检查是否有实际的论文项（"- " 开头的行，且长度大于2）
                    lines_after_header = paper_list_section.split("\n")[1:]  # 跳过标题行
                    has_actual_papers = any(line.strip().startswith("- ") and len(line.strip()) > 2 
                                          for line in lines_after_header)
                    
                    # 如果流式输出已结束，且没有找到实际论文，则判断为第一阶段无结果
                    if real_stream_finished and not has_actual_papers:
                        early_exit = True
                        yield create_agent_status_html([
                            ('completed', '第一阶段：检索论文', '检索完成（无结果）', ''),
                            ('cancelled', '第二阶段：详细分析', '已取消', '')
                        ]), virtual_buffer, enabled_submit
                        break
                
                # 根据实际状态更新UI（对应RPC的两个阶段）
                current_status = []
                
                # 第一阶段：检索论文
                if stage1_completed:
                    current_status.append(('completed', '第一阶段：检索论文', '检索完成', ''))
                elif stage1_started:
                    current_status.append(('running', '第一阶段：检索论文', '检索中', ''))
                else:
                    current_status.append(('pending', '第一阶段：检索论文', '等待开始', ''))
                
                # 第二阶段：详细分析
                if stage2_completed:
                    answer_with_indicator = virtual_buffer
                    if not real_stream_finished or virtual_index < len(real_chunks):
                        answer_with_indicator += "\n\n---\n*🔄 正在生成中。..*"
                    current_status.append(('running', '第二阶段：详细分析', '生成回答中', ''))
                elif stage2_started:
                    current_status.append(('running', '第二阶段：详细分析', '分析中', ''))
                    answer_with_indicator = virtual_buffer
                elif stage1_completed:
                    current_status.append(('pending', '第二阶段：详细分析', '等待开始', ''))
                    answer_with_indicator = virtual_buffer
                else:
                    current_status.append(('pending', '第二阶段：详细分析', '等待开始', ''))
                    answer_with_indicator = virtual_buffer
                
                yield create_agent_status_html(current_status), answer_with_indicator, disabled_submit
                
                # 控制虚拟流式速度
                time.sleep(0.005)  # 5ms间隔
                
            elif real_stream_finished and virtual_index >= len(real_chunks):
                # 所有数据都已输出，最后检查一次第一阶段是否无结果
                has_stage1_complete_final = "✅ 找到以下相关论文：" in virtual_buffer
                has_stage2_start_final = "📊 正在详细分析" in virtual_buffer
                has_apology_final = "抱歉" in virtual_buffer and ("没有找到" in virtual_buffer or "没有论文" in virtual_buffer or "无法回答" in virtual_buffer)
                
                # 如果第一阶段完成但没有进入第二阶段，检查是否有实际论文
                if has_stage1_complete_final and not has_stage2_start_final and not has_apology_final:
                    list_start = virtual_buffer.find("✅ 找到以下相关论文：")
                    list_end = virtual_buffer.find("📊 正在详细分析", list_start)
                    if list_end == -1:
                        list_end = len(virtual_buffer)
                    paper_list_section = virtual_buffer[list_start:list_end]
                    lines_after_header = paper_list_section.split("\n")[1:]
                    has_actual_papers = any(line.strip().startswith("- ") and len(line.strip()) > 2 
                                          for line in lines_after_header)
                    
                    # 如果没有实际论文，则判断为第一阶段无结果
                    if not has_actual_papers:
                        early_exit = True
                        yield create_agent_status_html([
                            ('completed', '第一阶段：检索论文', '检索完成（无结果）', ''),
                            ('cancelled', '第二阶段：详细分析', '已取消', '')
                        ]), virtual_buffer, enabled_submit
                        break
                
                # 所有数据都已输出
                break
            else:
                # 等待新数据
                time.sleep(0.01)  # 10ms检查一次
        
        # 如果提前退出（没找到论文），直接返回
        if early_exit:
            return
        
        # 确保线程结束
        query_thread.join(timeout=1)
        
        # 打印完整的LLM回复内容到日志
        if virtual_buffer:
            print(f"\n=== LLM回复内容 ===")
            print(virtual_buffer)
            print("=== 回复结束 ===\n")
        
        # 最终检查是否有错误
        try:
            error = error_queue.get_nowait()
            error_status = [
                ('completed', '第一阶段：检索论文', '检索完成', ''),
                ('error', '第二阶段：详细分析', '系统繁忙', '')
            ]
            yield create_agent_status_html(error_status), "### ⚠️ 系统繁忙\n\n抱歉，当前系统负载较高，请稍后重试。\n\n**建议操作：**\n- 请等待1-2分钟后重新提交问题\n- 尝试简化问题描述\n- 检查网络连接是否稳定\n\n如问题持续存在，请联系技术支持。", enabled_submit
            return
        except queue.Empty:
            pass
        
        # 如果没有收到任何输出，使用备用结果
        if not virtual_buffer:
            try:
                virtual_buffer = result_queue.get_nowait()
            except queue.Empty:
                virtual_buffer = "抱歉，生成回答时遇到问题，请重试。"
        
        # 完成（根据实际状态更新）
        final_status = []
        if stage1_completed or stage1_started:
            final_status.append(('completed', '第一阶段：检索论文', '检索完成', ''))
        else:
            final_status.append(('completed', '第一阶段：检索论文', '检索完成', ''))
        
        if stage2_completed or stage2_started:
            final_status.append(('completed', '第二阶段：详细分析', '回答完成', ''))
        else:
            final_status.append(('completed', '第二阶段：详细分析', '回答完成', ''))
        
        yield create_agent_status_html(final_status), virtual_buffer, enabled_submit

    with gr.Blocks(theme=gr.themes.Soft(), css="""
        :root {
            --bg-primary: #ffffff;
            --bg-secondary: #f8fafc;
            --bg-tertiary: #f1f5f9;
            --text-primary: #1f2937;
            --text-secondary: #6b7280;
            --text-muted: #9ca3af;
            --border-color: #e5e7eb;
            --border-hover: #d1d5db;
            --accent-primary: #6366f1;
            --accent-secondary: #8b5cf6;
            --accent-bg: #f0f4ff;
            --success-color: #10b981;
            --success-bg: #f0fdf4;
            --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.1);
            --shadow-md: 0 4px 6px rgba(0, 0, 0, 0.1);
            --shadow-lg: 0 6px 12px rgba(0, 0, 0, 0.15);
        }
        
        .dark {
            --bg-primary: #1f2937;
            --bg-secondary: #111827;
            --bg-tertiary: #374151;
            --text-primary: #f9fafb;
            --text-secondary: #d1d5db;
            --text-muted: #9ca3af;
            --border-color: #374151;
            --border-hover: #4b5563;
            --accent-primary: #818cf8;
            --accent-secondary: #a78bfa;
            --accent-bg: #1e1b4b;
            --success-color: #10b981;
            --success-bg: #064e3b;
            --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.3);
            --shadow-md: 0 4px 6px rgba(0, 0, 0, 0.3);
            --shadow-lg: 0 6px 12px rgba(0, 0, 0, 0.4);
        }
        
        .gradio-container {
            max-width: 1400px !important;
            margin: 0 auto !important;
            background: var(--bg-secondary) !important;
            color: var(--text-primary) !important;
        }
        
        /* 介绍横幅样式 */
        .intro-banner {
            background: linear-gradient(135deg, var(--accent-bg) 0%, rgba(99, 102, 241, 0.1) 100%);
            padding: 20px 24px;
            border-radius: 16px;
            margin: 20px 0;
            border: 1px solid var(--accent-primary);
        }
        
        .intro-text {
            color: var(--accent-primary);
            margin: 0;
            font-size: 16px;
            line-height: 1.6;
        }
        
        #main-container {
            display: flex;
            gap: 24px;
            align-items: stretch;
        }
        
        #left-panel {
            flex: 0 0 400px;
        }
        
        #right-panel {
            flex: 1;
            min-width: 0;
        }
        
        #question-input textarea {
            border-radius: 12px;
            border: 2px solid var(--border-color);
            background: var(--bg-primary);
            color: var(--text-primary);
            transition: all 0.3s;
            font-size: 16px;
        }
        
        #question-input textarea:focus {
            border-color: var(--accent-primary);
            box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
        }
        
        #submit-btn {
            background: linear-gradient(135deg, var(--accent-primary) 0%, var(--accent-secondary) 100%);
            border: none;
            color: white;
            font-weight: 600;
            font-size: 16px;
            padding: 12px 24px;
            border-radius: 12px;
            transition: all 0.3s;
            box-shadow: var(--shadow-md);
        }
        
        #submit-btn:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow-lg);
        }
        
        
        .markdown-text {
            font-size: 16px;
            line-height: 1.8;
            color: var(--text-primary);
        }
        
        .markdown-text h3 {
            color: var(--text-primary);
            margin-top: 24px;
            margin-bottom: 16px;
        }
        
        .markdown-text blockquote {
            border-left: 4px solid var(--accent-primary);
            background: var(--accent-bg);
            padding: 16px;
            margin: 16px 0;
            border-radius: 8px;
        }
        
        .markdown-text code {
            background: var(--bg-tertiary);
            color: var(--text-primary);
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 14px;
        }
        
        #answer-container {
            background: var(--bg-primary);
            border-radius: 16px;
            padding: 24px;
            box-shadow: var(--shadow-sm);
            min-height: 600px;
            max-height: 800px;
            overflow-y: auto;
            border: 1px solid var(--border-color);
            scroll-behavior: smooth;
        }
        
        #answer-container::-webkit-scrollbar {
            width: 8px;
        }
        
        #answer-container::-webkit-scrollbar-track {
            background: var(--bg-tertiary);
            border-radius: 4px;
        }
        
        #answer-container::-webkit-scrollbar-thumb {
            background: var(--border-hover);
            border-radius: 4px;
        }
        
        #answer-container::-webkit-scrollbar-thumb:hover {
            background: var(--text-muted);
        }
        
        /* 主题切换按钮 */
        .theme-toggle {
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 1000;
            background: var(--bg-primary);
            border: 2px solid var(--border-color);
            border-radius: 50%;
            width: 50px;
            height: 50px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: all 0.3s;
            box-shadow: var(--shadow-md);
        }
        
        .theme-toggle:hover {
            transform: scale(1.1);
            box-shadow: var(--shadow-lg);
        }
        
        .theme-toggle svg {
            width: 24px;
            height: 24px;
            color: var(--text-primary);
        }
        
        /* 主题选择器 */
        .theme-selector {
            position: fixed;
            top: 80px;
            right: 20px;
            z-index: 1001;
            background: var(--bg-primary);
            border: 2px solid var(--border-color);
            border-radius: 12px;
            padding: 8px;
            box-shadow: var(--shadow-lg);
            min-width: 160px;
        }
        
        .theme-option {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 8px 12px;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s;
            color: var(--text-primary);
        }
        
        .theme-option:hover {
            background: var(--bg-tertiary);
        }
        
        .theme-preview {
            width: 20px;
            height: 20px;
            border-radius: 4px;
            border: 2px solid var(--border-color);
            position: relative;
        }
        
        .light-preview {
            background: linear-gradient(45deg, #ffffff 50%, #f8fafc 50%);
        }
        
        .dark-preview {
            background: linear-gradient(45deg, #1f2937 50%, #111827 50%);
        }
        
        .auto-preview {
            background: linear-gradient(45deg, #ffffff 25%, #1f2937 25%, #1f2937 75%, #ffffff 75%);
        }
        
        .auto-preview::after {
            content: 'A';
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            font-size: 10px;
            font-weight: bold;
            color: var(--text-primary);
        }
        
        /* 隐藏Gradio设置面板 */
        .gradio-container .settings-panel,
        .gradio-container [data-testid="settings-button"],
        .gradio-container .settings-button,
        .gradio-container button[aria-label*="Settings"],
        .gradio-container button[aria-label*="设置"],
        .gradio-container .settings,
        .gradio-container .gradio-settings,
        .gradio-container [class*="settings"],
        .gradio-container [id*="settings"],
        .gradio-container button[title*="Settings"],
        .gradio-container button[title*="设置"] {
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
            pointer-events: none !important;
        }
        
        /* 上传浮层样式 */
        .upload-modal-overlay {
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            width: 100% !important;
            height: 100% !important;
            background: rgba(0, 0, 0, 0.5) !important;
            z-index: 10000 !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }
        
        .upload-modal-overlay > div {
            background: var(--bg-primary) !important;
            border-radius: 12px !important;
            padding: 24px !important;
            max-width: 600px !important;
            width: 90% !important;
            height: fit-content !important;
            max-height: fit-content !important;
            overflow-y: visible !important;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3) !important;
            position: relative !important;
            display: flex !important;
            flex-direction: column !important;
        }
        
        /* 确保浮层内容不会撑满屏幕 */
        .upload-modal-overlay .gradio-column {
            height: auto !important;
            max-height: none !important;
            min-height: auto !important;
            flex: 0 0 auto !important;
        }
        
        .upload-modal-overlay .gradio-row {
            height: auto !important;
            max-height: none !important;
            flex: 0 0 auto !important;
        }
        
        /* 透明占位元素 */
        .upload-spacer {
            flex: 0 0 1px !important;
            height: 1px !important;
            min-height: 1px !important;
            max-height: 1px !important;
            visibility: hidden !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        
        /* 上传状态和进度样式 - 隐藏空内容 */
        .upload-status:empty,
        .upload-status > div:only-child[style*="display:none"] {
            display: none !important;
            min-height: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        
        .upload-progress:empty {
            display: none !important;
            min-height: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        
        /* 确保初始状态不显示 */
        .upload-status[style*="display: none"],
        .upload-progress[style*="display: none"] {
            display: none !important;
        }
        
        /* 处理中动效 */
        .processing-indicator {
            display: flex;
            align-items: center;
            gap: 16px;
            padding: 20px;
            background: var(--bg-secondary);
            border-radius: 8px;
            border: 2px solid var(--accent-primary);
        }
        
        .processing-spinner {
            width: 40px;
            height: 40px;
            border: 4px solid var(--border-color);
            border-top-color: var(--accent-primary);
            border-radius: 50%;
            animation: processing-spin 1s linear infinite;
            flex-shrink: 0;
        }
        
        @keyframes processing-spin {
            to { transform: rotate(360deg); }
        }
        
        .processing-text {
            flex: 1;
        }
        
        .processing-text strong {
            color: var(--accent-primary);
            font-size: 16px;
        }
        
        /* 关闭按钮容器 - 防止占据剩余空间 */
        .upload-close-row {
            flex: 0 0 auto !important;
            height: auto !important;
            min-height: auto !important;
            max-height: 50px !important;
            margin-top: 16px !important;
            padding: 0 !important;
            display: flex !important;
            justify-content: center !important;
            align-items: center !important;
            width: 100% !important;
        }
        
        .upload-close-row > div {
            flex: 1 1 auto !important;
            height: auto !important;
            min-height: auto !important;
            max-height: 50px !important;
            display: flex !important;
            justify-content: center !important;
        }
        
        /* 关闭按钮样式 */
        .upload-close-btn {
            width: 100% !important;
            max-width: 400px !important;
            min-width: 200px !important;
            flex: 0 1 auto !important;
            height: auto !important;
            min-height: auto !important;
            max-height: 40px !important;
            padding: 0 !important;
            margin: 0 auto !important;
            line-height: normal !important;
        }
        
        .upload-close-btn .wrap {
            padding: 0 !important;
            margin: 0 !important;
            height: auto !important;
            min-height: auto !important;
            max-height: 40px !important;
        }
        
        .upload-close-btn button {
            padding: 8px 20px !important;
            height: 36px !important;
            min-height: 36px !important;
            max-height: 36px !important;
            line-height: 1.2 !important;
            font-size: 14px !important;
            box-sizing: border-box !important;
        }
        
        .upload-close-btn .wrap button {
            height: 36px !important;
            min-height: 36px !important;
            max-height: 36px !important;
        }
        
        /* 限制上传文件按钮大小 */
        .upload-file-input {
            max-width: 100% !important;
            width: 100% !important;
        }
        
        .upload-file-input .wrap {
            max-width: 100% !important;
            width: 100% !important;
        }
        
        .upload-file-input .wrap .file {
            max-width: 100% !important;
            width: 100% !important;
            overflow: hidden !important;
        }
        
        /* 隐藏Gradio的齿轮图标等设置相关元素 */
        .gradio-container svg[data-testid*="settings"],
        .gradio-container svg[aria-label*="Settings"],
        .gradio-container .icon-settings,
        .gradio-container .settings-icon {
            display: none !important;
        }
        
        /* 深色模式下的特殊样式 */
        .dark .markdown-text blockquote {
            background: rgba(30, 27, 75, 0.3);
        }
        
        .dark #question-input textarea::placeholder {
            color: var(--text-muted);
        }
        
        /* 自动检测系统主题 */
        @media (prefers-color-scheme: dark) {
            .gradio-container:not(.light) {
                --bg-primary: #1f2937;
                --bg-secondary: #111827;
                --bg-tertiary: #374151;
                --text-primary: #f9fafb;
                --text-secondary: #d1d5db;
                --text-muted: #9ca3af;
                --border-color: #374151;
                --border-hover: #4b5563;
                --accent-primary: #818cf8;
                --accent-secondary: #a78bfa;
                --accent-bg: #1e1b4b;
                --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.3);
                --shadow-md: 0 4px 6px rgba(0, 0, 0, 0.3);
                --shadow-lg: 0 6px 12px rgba(0, 0, 0, 0.4);
            }
        }
    """) as demo:
        # 主题选择器 - 使用Gradio组件
        with gr.Row(visible=False):
            theme_trigger = gr.Button("", elem_id="theme-trigger")
            theme_output = gr.Textbox("", elem_id="theme-output")
        
        # 主题选择器HTML
        theme_selector = gr.HTML("""
        <div class="theme-toggle" id="theme-toggle-btn" title="选择主题">
            <svg id="theme-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="5"/>
                <path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>
            </svg>
        </div>
        
        <div id="theme-selector" class="theme-selector" style="display: none;">
            <div class="theme-option" data-theme="light">
                <div class="theme-preview light-preview"></div>
                <span>浅色模式</span>
            </div>
            <div class="theme-option" data-theme="dark">
                <div class="theme-preview dark-preview"></div>
                <span>深色模式</span>
            </div>
            <div class="theme-option" data-theme="auto">
                <div class="theme-preview auto-preview"></div>
                <span>跟随系统</span>
            </div>
        </div>
        """)

        gr.Markdown("""
        # 📚 学术论文检索系统
        
        <div class="intro-banner">
            <p class="intro-text">
                <strong>💡 智能论文检索与问答系统</strong><br>
                学术论文检索系统是一款专业的AI工具，帮助您快速检索和分析学术论文。系统通过大语言模型和知识图谱技术，提供智能论文检索、相关性分析和深度问答功能，让您能够高效地从海量论文中找到所需信息。
            </p>
        </div>
        """)

        with gr.Row(elem_id="main-container"):
            with gr.Column(elem_id="left-panel"):
                with gr.Group():
                    question = gr.Textbox(
                        label="🔍 请输入您的检索问题",
                        placeholder="例如：关于神经网络解码的研究有哪些？\n或：如何处理多会话神经数据？",
                        lines=3,
                        elem_id="question-input"
                    )
                    
                    # 多标准模式配置
                    # 统一读取标准体系配置
                    standards_cfg = cfg.get('standards', {})
                    enabled_standards = [std for std, std_cfg in standards_cfg.items() 
                                       if std_cfg.get('enabled', True)]
                    
                    # 构建标准体系 choices（统一处理）
                    standard_choices = []
                    for std, std_cfg in standards_cfg.items():
                        if std_cfg.get('enabled', True):
                            desc = std_cfg.get('description', std)
                            standard_choices.append((f"{std} - {desc}", std))
                    
                    # 如果没有启用的标准体系，使用默认值
                    if not standard_choices:
                        standard_choices = [("GB - 中国国家标准", "GB")]
                        enabled_standards = ["GB"]
                    
                    # 确保 enabled_standards 是列表类型，且所有值都是字符串
                    if not isinstance(enabled_standards, list):
                        enabled_standards = [str(enabled_standards)] if enabled_standards else []
                    else:
                        enabled_standards = [str(std) for std in enabled_standards]
                    
                    # 确保 enabled_standards 中的值都在 choices 中
                    choice_values = [str(choice[1]) for choice in standard_choices]
                    enabled_standards = [std for std in enabled_standards if std in choice_values]
                    if not enabled_standards and standard_choices:
                        enabled_standards = [str(standard_choices[0][1])]
                    
                    # 调试输出（可以注释掉）
                    # print(f"DEBUG: standard_choices={standard_choices}")
                    # print(f"DEBUG: enabled_standards={enabled_standards}")
                    # print(f"DEBUG: choice_values={choice_values}")
                    
                    if MULTI_STANDARD_ENABLED and len(enabled_standards) > 1:
                        with gr.Accordion("🔧 高级设置", open=False):
                            mode_choice = gr.Radio(
                                choices=[
                                    ("🚀 智能模式", "agent"),
                                    ("🔄 传统模式", "traditional")
                                ],
                                value="agent",
                                label="查询模式",
                                info="智能模式：自动检索相关论文\n传统模式：使用默认检索方式"
                            )
                            
                            standard_selector = gr.CheckboxGroup(
                                choices=standard_choices,
                                value=enabled_standards,
                                label="📚 论文库",
                                info="选择要检索的论文库"
                            )
                    else:
                        mode_choice = gr.Radio(
                            choices=[("🔄 传统模式", "traditional")],
                            value="traditional", 
                            visible=False
                        )
                        standard_selector = gr.CheckboxGroup(
                            choices=standard_choices,
                            value=enabled_standards, 
                            visible=False
                        )
                    
                    with gr.Row():
                        submit = gr.Button("🚀 开始检索", variant="primary", elem_id="submit-btn", scale=2)
                        upload_btn = gr.Button("📄 上传论文", variant="secondary", scale=1)
                
                # 检索状态显示
                agent_status = gr.HTML(
                    label="检索状态",
                    value=create_agent_status_html()
                )
                
                # 示例问题
                gr.Examples(
                    examples=[
                        "关于神经网络解码的研究有哪些？",
                        "如何处理多会话神经数据？",
                        "POYO框架的核心思想是什么？",
                        "有哪些关于alpha挖掘的评估方法？",
                        "脑机接口相关的论文有哪些？",
                        "关于EEG信号处理的研究",
                        "强化学习在金融领域的应用",
                        "推荐系统中的注意力机制"
                    ],
                    inputs=question,
                    label="💭 快速示例"
                )
            
            with gr.Column(elem_id="right-panel"):
                gr.Markdown("### 📋 检索结果")
                answer = gr.Markdown(
                    value="*🤖 论文检索系统已就绪，请在左侧输入您的检索问题，我将为您查找相关论文并回答问题。*",
                    elem_classes=["markdown-text"],
                    elem_id="answer-container"
                )

        # 事件处理
        submit.click(
            process_with_animation,
            inputs=[question, mode_choice, standard_selector],
            outputs=[agent_status, answer, submit],
            scroll_to_output=True
        )
        
        question.submit(
            process_with_animation,
            inputs=[question, mode_choice, standard_selector],
            outputs=[agent_status, answer, submit],
            scroll_to_output=True
        )
        
        # 上传对话框（使用条件显示）
        # 使用Column实现浮层效果（配合CSS）
        with gr.Column(visible=False, elem_classes=["upload-modal-overlay"]) as upload_modal:
            gr.Markdown("### 📄 上传论文")
            gr.Markdown("""
            <div style="padding: 10px; background: var(--bg-tertiary); border-radius: 8px; margin-bottom: 15px;">
                <p style="margin: 0; color: var(--text-secondary);">
                    <strong>⚠️ 体验说明：</strong>上传功能仅供体验使用，无法达到最佳效果。请确保文件符合以下要求：
                </p>
                <ul style="margin: 10px 0 0 20px; color: var(--text-secondary);">
                    <li>文件格式：PDF</li>
                    <li>文件大小：小于5MB</li>
                    <li>页数限制：小于20页</li>
                </ul>
            </div>
            """)
            
            upload_file = gr.File(
                label="选择PDF文件",
                file_types=[".pdf"],
                type="filepath",
                elem_classes=["upload-file-input"]
            )
            
            upload_status = gr.HTML(value="<div style='display:none;'></div>", elem_classes=["upload-status"])
            upload_progress = gr.Markdown(value="", elem_classes=["upload-progress"], visible=False)
            
            # 将关闭按钮放在独立的容器中，防止占据剩余空间
            with gr.Row(elem_classes=["upload-close-row"]):
                upload_close_btn = gr.Button("关闭", variant="secondary", scale=1, min_width=100, elem_classes=["upload-close-btn"])
        
        # 上传按钮点击事件 - 显示浮层
        def show_upload_modal():
            return gr.Column(visible=True)
        
        upload_btn.click(
            show_upload_modal,
            outputs=upload_modal
        )
        
        def hide_upload_modal_and_reset():
            """关闭上传对话框并重置状态（清除文件选择，但保留本地文件）"""
            return (
                gr.Column(visible=False),  # upload_modal
                "<div style='display:none;'></div>",  # upload_status - 重置为隐藏状态
                "",  # upload_progress
                gr.Button(visible=True),  # upload_close_btn
                gr.Markdown(visible=False),  # upload_progress visibility
                None  # upload_file - 清除文件选择（但本地文件保留）
            )
        
        upload_close_btn.click(
            hide_upload_modal_and_reset,
            outputs=[upload_modal, upload_status, upload_progress, upload_close_btn, upload_progress, upload_file]
        )
        
        # 上传文件处理（流式处理，显示进度）
        def process_upload_stream(file_path, cfg_dict):
            """处理上传的PDF文件（流式版本）"""
            if file_path is None:
                yield "请选择PDF文件", "", gr.Button(visible=True)
                return
            
            try:
                from pathlib import Path
                pdf_path = Path(file_path)
                
                # 检查文件扩展名
                if pdf_path.suffix.lower() != '.pdf':
                    yield "❌ 错误：只支持PDF文件", "", gr.Button(visible=True)
                    return
                
                # 一旦开始处理，立即隐藏关闭按钮
                yield "📤 正在上传文件...", "", gr.Button(visible=False)
                
                # 获取MinerU token（从配置文件或环境变量读取）
                mineru_token = cfg_dict.get('mineru', {}).get('api_token', '') or os.getenv('MINERU_API_TOKEN', '')
                
                # 处理上传（流式处理，实时显示进度）
                success = None
                message = ""
                processing_started = False
                
                gen = process_uploaded_pdf_stream(pdf_path, mineru_token, cfg_dict)
                
                for status_msg, progress_msg in gen:
                    if status_msg == "__FINAL__":
                        # 这是最终结果
                        message = progress_msg
                        # 根据消息判断成功或失败（成功消息通常包含"成功处理文档"）
                        success = "成功处理文档" in message
                        break
                    else:
                        # 检测是否进入"分析文档内容"阶段
                        if "正在处理文档" in status_msg and "分析文档内容" in progress_msg:
                            processing_started = True
                            # 显示带动效的分析提示
                            status_html = """
                            <div class="processing-indicator">
                                <div class="processing-spinner"></div>
                                <div class="processing-text">
                                    <strong>🤖 正在分析文档内容...</strong>
                                    <p style="margin: 8px 0 0 0; color: var(--text-secondary); font-size: 13px;">
                                        此步骤需要1-2分钟，请耐心等待
                                    </p>
                                </div>
                            </div>
                            """
                            yield status_html, progress_msg, gr.Button(visible=False), gr.Markdown(visible=True)
                        else:
                            # 实时更新进度
                            yield status_msg, progress_msg, gr.Button(visible=False), gr.Markdown(visible=True)
                
                if success:
                    # 成功时显示关闭按钮
                    yield (
                        f"✅ {message}",
                        "上传完成！文件已处理并添加到论文库中。您现在可以使用检索功能查找这篇论文。",
                        gr.Button(visible=True),
                        gr.Markdown(visible=True)
                    )
                else:
                    # 失败时也显示关闭按钮
                    yield (
                        f"❌ {message}",
                        "处理失败，请检查文件格式或稍后重试。",
                        gr.Button(visible=True),
                        gr.Markdown(visible=True)
                    )
            except Exception as e:
                import traceback
                import logging
                logging.error(f"Upload error: {e}\n{traceback.format_exc()}")
                yield "❌ 处理失败", "处理过程中发生错误，请检查文件格式或稍后重试。", gr.Button(visible=True), gr.Markdown(visible=True)
        
        upload_file.upload(
            process_upload_stream,
            inputs=[upload_file, gr.State(cfg)],
            outputs=[upload_status, upload_progress, upload_close_btn],
            show_progress="full"
        )
        
        # 主题切换逻辑
        def handle_theme_change(theme):
            return theme
        
        # 使用JavaScript处理主题切换
        demo.load(
            None,
            None,
            js="""
            function() {
                // 初始化主题
                function initTheme() {
                    const container = document.querySelector('.gradio-container');
                    const icon = document.getElementById('theme-icon');
                    const savedTheme = localStorage.getItem('theme');
                    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
                    
                    if (savedTheme === 'dark') {
                        container.classList.add('dark');
                        if (icon) icon.innerHTML = '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>';
                    } else if (savedTheme === 'light') {
                        container.classList.add('light');
                        if (icon) icon.innerHTML = '<circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>';
                    } else {
                        // auto 或未设置
                        if (prefersDark) {
                            container.classList.add('dark');
                            if (icon) icon.innerHTML = '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>';
                        } else {
                            container.classList.add('light');
                            if (icon) icon.innerHTML = '<circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>';
                        }
                    }
                }
                
                // 选择主题
                function selectTheme(theme) {
                    const container = document.querySelector('.gradio-container');
                    const icon = document.getElementById('theme-icon');
                    const selector = document.getElementById('theme-selector');
                    
                    // 移除所有主题类
                    container.classList.remove('light', 'dark');
                    
                    if (theme === 'auto') {
                        const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
                        if (prefersDark) {
                            container.classList.add('dark');
                            if (icon) icon.innerHTML = '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>';
                        } else {
                            container.classList.add('light');
                            if (icon) icon.innerHTML = '<circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>';
                        }
                        localStorage.setItem('theme', 'auto');
                    } else if (theme === 'dark') {
                        container.classList.add('dark');
                        if (icon) icon.innerHTML = '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>';
                        localStorage.setItem('theme', 'dark');
                    } else {
                        container.classList.add('light');
                        if (icon) icon.innerHTML = '<circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>';
                        localStorage.setItem('theme', 'light');
                    }
                    
                    if (selector) selector.style.display = 'none';
                }
                
                // 延迟执行以确保DOM已加载
                setTimeout(() => {
                    initTheme();
                    
                    // 绑定主题切换按钮事件
                    const toggleBtn = document.getElementById('theme-toggle-btn');
                    if (toggleBtn) {
                        toggleBtn.addEventListener('click', function() {
                            const selector = document.getElementById('theme-selector');
                            if (selector) {
                                selector.style.display = selector.style.display === 'none' ? 'block' : 'none';
                            }
                        });
                    }
                    
                    // 绑定主题选项事件
                    const themeOptions = document.querySelectorAll('.theme-option');
                    themeOptions.forEach(option => {
                        option.addEventListener('click', function() {
                            const theme = this.getAttribute('data-theme');
                            selectTheme(theme);
                        });
                    });
                    
                    // 点击其他地方关闭选择器
                    document.addEventListener('click', function(e) {
                        const selector = document.getElementById('theme-selector');
                        const toggle = document.getElementById('theme-toggle-btn');
                        if (selector && toggle && !toggle.contains(e.target) && !selector.contains(e.target)) {
                            selector.style.display = 'none';
                        }
                    });
                    
                    // 监听系统主题变化
                    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function(e) {
                        const savedTheme = localStorage.getItem('theme');
                        if (savedTheme === 'auto' || !savedTheme) {
                            initTheme();
                        }
                    });
                }, 100);
            }
            """
        )

    # 启用队列以确保生成器流式在部分版本中稳定工作
    demo.queue()
    return demo


def main():
    ap = argparse.ArgumentParser(description='Web UI for Paper Retrieval System')
    ap.add_argument('-c', '--config', default='../config.yaml')
    ap.add_argument('--server-name', default='127.0.0.1')
    ap.add_argument('--server-port', type=int, default=7007)
    ap.add_argument('--share', action='store_true')
    args = ap.parse_args()

    demo = build_ui(args.config)
    demo.launch(server_name=args.server_name, server_port=args.server_port, share=args.share)


if __name__ == '__main__':
    main()