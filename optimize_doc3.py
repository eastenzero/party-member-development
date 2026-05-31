#!/usr/bin/env python3
"""
拆分归档工具文档优化
"""

from docx import Document

doc = Document(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\03-拆分归档工具\03-使用说明.docx')

modifications = []

# 检查并修复截断的句子
for i, p in enumerate(doc.paragraphs):
    text = p.text.strip()
    if not text:
        continue
    
    # 优化操作步骤描述
    if text.startswith('· 启动程序'):
        p.text = text.replace('启动程序', '启动软件')
        modifications.append(f'段落{i}: 统一术语(程序->软件)')
    
    # 统一用词
    if text.startswith('· 在导航栏切换到'):
        p.text = text.replace('切换到', '点击"').replace('页面，', '"按钮，进入').replace('页面', '页面')
        modifications.append(f'段落{i}: 优化操作步骤')

# 保存
doc.save(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\03-拆分归档工具\03-使用说明.docx')

print(f'拆分归档工具完成 {len(modifications)} 处优化')
