#!/usr/bin/env python3
"""
软著文档图片编号规范化脚本
- 分章编号：图X-X
- 添加引用文字：如图X-X所示
"""

from docx import Document
from docx.shared import Pt
import re
import os


def get_chapter_number(paragraphs, current_idx):
    """获取当前段落所属的章号"""
    chapter_num = 0
    for i in range(current_idx, -1, -1):
        p = paragraphs[i]
        if p.style.name == 'Heading 1':
            text = p.text.strip()
            # 尝试从标题中提取数字
            match = re.match(r'^(\d+)\s+', text)
            if match:
                return int(match.group(1))
    return chapter_num


def is_figure_caption(text):
    """判断是否是图片标题行"""
    text = text.strip()
    return text.startswith('图：') or re.match(r'^图\d+[-\d]*\s+', text)


def extract_figure_desc(text):
    """提取图片描述文字"""
    text = text.strip()
    if text.startswith('图：'):
        return text[2:].strip()
    # 移除已有的编号
    text = re.sub(r'^图\d+[-\d]*\s*[:：]?\s*', '', text)
    return text


def process_document(docx_path, output_path):
    """处理单个文档"""
    print(f"\n处理: {docx_path}")
    doc = Document(docx_path)
    
    paragraphs = doc.paragraphs
    
    # 第一步：收集所有图片标题并分配编号
    figure_info = []  # [(para_idx, chapter_num, figure_num_in_chapter, old_text, new_text)]
    chapter_figure_count = {}  # 记录每章的图片计数
    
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
                'desc': desc
            })
    
    print(f"  找到 {len(figure_info)} 张图片")
    for fig in figure_info[:5]:  # 显示前5个
        print(f"    第{fig['chapter']}章-图{fig['num']}: {fig['desc'][:30]}...")
    if len(figure_info) > 5:
        print(f"    ... 还有 {len(figure_info)-5} 张")
    
    # 第二步：在正文段落中添加引用
    # 策略：在图片标题前的段落中，如果包含图片描述关键词，则添加引用
    modified_count = 0
    
    for fig in figure_info:
        para_idx = fig['idx']
        fig_ref = f"图{fig['chapter']}-{fig['num']}"
        fig_desc = fig['desc']
        
        # 向前查找最近的几个段落，尝试添加引用
        # 策略：在图片标题之前的1-3个段落中，寻找包含描述关键词的段落
        search_start = max(0, para_idx - 5)
        
        for j in range(para_idx - 1, search_start, -1):
            p = paragraphs[j]
            text = p.text.strip()
            
            # 跳过标题、空行、已有引用的段落
            if not text or p.style.name.startswith('Heading'):
                continue
            if '所示' in text or '见图' in text or '如图' in text:
                continue
            if is_figure_caption(text):
                continue
            
            # 提取关键词（去掉常见词）
            keywords = [w for w in fig_desc.split() if len(w) >= 2 and w not in 
                       ['页面', '界面', '视图', '系统', '基础', '完成', '后的']]
            
            # 如果段落中包含描述中的关键词，则添加引用
            if keywords:
                matched = False
                for kw in keywords[:2]:  # 使用前2个关键词
                    if kw in text and len(text) > 10:
                        matched = True
                        break
                
                if matched:
                    # 在段落末尾添加引用
                    if text.endswith('。') or text.endswith('，') or text.endswith('；'):
                        new_text = text + f"（见{fig_ref}）"
                    else:
                        new_text = text + f"（见{fig_ref}）"
                    
                    p.text = new_text
                    modified_count += 1
                    break
    
    print(f"  添加了 {modified_count} 处引用")
    
    # 第三步：修改图片标题
    for fig in figure_info:
        p = paragraphs[fig['idx']]
        p.text = fig['new']
    
    # 保存文档
    doc.save(output_path)
    print(f"  已保存: {output_path}")
    return len(figure_info), modified_count


def main():
    base_dir = r"C:\Users\Administrator\Documents\ruanzhu\最终结果 - 副本"
    
    # 三个软件模块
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
