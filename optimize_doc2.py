#!/usr/bin/env python3
"""
数据脱敏工具文档优化
"""

from docx import Document

doc = Document(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\02-数据脱敏工具\03-使用说明.docx')

modifications = []

# 检查并修复截断的句子
for i, p in enumerate(doc.paragraphs):
    text = p.text.strip()
    if not text:
        continue
    
    # 修复以逗号结尾但未完成的句子
    if text.endswith(('，', ',')) and len(text) > 50:
        # 检查是否是段落中间截断
        if text.count('。') == 0:
            continue
    
    # 优化操作步骤描述
    if text.startswith('· 启动程序'):
        p.text = text.replace('启动程序', '启动软件')
        modifications.append(f'段落{i}: 统一术语')

# 保存
doc.save(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\02-数据脱敏工具\03-使用说明.docx')

print(f'数据脱敏工具完成 {len(modifications)} 处优化')
