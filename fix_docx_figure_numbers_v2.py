#!/usr/bin/env python3
"""
软著文档图片编号规范化脚本 V2
- 分章编号：图X-X
- 确保每张图片都被引用
"""

from docx import Document
from docx.shared import Pt
import re
import os


def get_chapter_number(paragraphs, current_idx):
    """获取当前段落所属的章号"""
    for i in range(current_idx, -1, -1):
        p = paragraphs[i]
        if p.style.name == 'Heading 1':
            text = p.text.strip()
            match = re.match(r'^(\d+)\s+', text)
            if match:
                return int(match.group(1))
    return 0


def is_figure_caption(text):
    """判断是否是图片标题行"""
    text = text.strip()
    return text.startswith('图：') or re.match(r'^图\d+[-\d]*\s+', text)


def extract_figure_desc(text):
    """提取图片描述文字"""
    text = text.strip()
    if text.startswith('图：'):
        return text[2:].strip()
    text = re.sub(r'^图\d+[-\d]*\s*[:：]?\s*', '', text)
    return text


def should_add_reference(p, text):
    """判断是否应该在段落中添加引用"""
    if not text or len(text) < 5:
        return False
    if p.style.name.startswith('Heading'):
        return False
    if '所示' in text or '见图' in text or '如图' in text:
        return False
    if is_figure_caption(text):
        return False
    return True


def process_document(docx_path, output_path):
    """处理单个文档"""
    print(f"\n处理: {docx_path}")
    doc = Document(docx_path)
    paragraphs = doc.paragraphs
    
    # 第一步：收集所有图片标题并分配编号
    figure_info = []
    chapter_figure_count = {}
    
    for i, p in enumerate(paragraphs):
        text = p.text.strip()
        if is_figure_caption(text):
            chapter_num = get_chapter_number(paragraphs, i)
            if chapter_num not in chapter_figure_count:
                chapter_figure_count[chapter_num] = 0
            chapter_figure_count[chapter_num] += 1
            figure_num = chapter_figure_count[chapter_num]
            
            desc = extract_figure_desc(text)
            new_text = f"图{chapter_num}-{figure_num} {desc}"
            
            figure_info.append({
                'idx': i,
                'chapter': chapter_num,
                'num': figure_num,
                'old': text,
                'new': new_text,
                'desc': desc,
                'ref_added': False
            })
    
    print(f"  找到 {len(figure_info)} 张图片")
    
    # 第二步：为每张图片添加引用
    # 策略：在图片标题前的段落中，选择最长的非空段落添加引用
    modified_count = 0
    
    for fig in figure_info:
        para_idx = fig['idx']
        fig_ref = f"图{fig['chapter']}-{fig['num']}"
        
        # 向前查找段落
        best_para_idx = -1
        best_para_length = 0
        
        for j in range(para_idx - 1, max(0, para_idx - 10), -1):
            p = paragraphs[j]
            text = p.text.strip()
            
            if not should_add_reference(p, text):
                continue
                
            # 优先选择长度适中的段落（10-200字）
            text_len = len(text)
            if 10 <= text_len <= 200 and text_len > best_para_length:
                best_para_idx = j
                best_para_length = text_len
        
        # 如果找到合适的段落，添加引用
        if best_para_idx >= 0:
            p = paragraphs[best_para_idx]
            text = p.text.strip()
            
            # 根据标点决定引用格式
            if text.endswith('。'):
                new_text = text[:-1] + f"，如图{fig_ref[1:]}所示。"
            elif text.endswith('，') or text.endswith('；'):
                new_text = text + f"如图{fig_ref[1:]}所示"
            else:
                new_text = text + f"（如图{fig_ref[1:]}所示）"
            
            p.text = new_text
            fig['ref_added'] = True
            modified_count += 1
    
    # 第三步：修改图片标题
    for fig in figure_info:
        p = paragraphs[fig['idx']]
        p.text = fig['new']
    
    # 统计
    ref_count = sum(1 for f in figure_info if f['ref_added'])
    print(f"  添加了 {ref_count}/{len(figure_info)} 处引用")
    
    # 保存文档
    doc.save(output_path)
    print(f"  已保存: {output_path}")
    
    return len(figure_info), ref_count


def main():
    base_dir = r"C:\Users\Administrator\Documents\ruanzhu\最终结果 - 副本"
    
    modules = [
        ("01-PartyFlow主系统", "PartyFlow-使用说明.docx"),
        ("02-数据脱敏工具", "PartyFlow 党员发展数据脱敏与测试样本生成工具-使用说明.docx"),
        ("03-拆分归档工具", "PartyFlow 党员发展备案表拆分导出与归档工具-使用说明.docx"),
    ]
    
    total_figures = 0
    total_refs = 0
    
    for module_dir, filename in modules:
        input_path = os.path.join(base_dir, module_dir, filename)
        output_path = os.path.join(base_dir, module_dir, filename.replace('.docx', '-已编号.docx'))
        
        if os.path.exists(input_path):
            fig_count, ref_count = process_document(input_path, output_path)
            total_figures += fig_count
            total_refs += ref_count
        else:
            print(f"文件不存在: {input_path}")
    
    print(f"\n=== 处理完成 ===")
    print(f"总计: {total_figures} 张图片，{total_refs} 处引用")


if __name__ == '__main__':
    main()
