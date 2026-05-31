#!/usr/bin/env python3
"""
按规范优化 PartyFlow 主系统文档 - 第1批优化
"""

from docx import Document

doc = Document(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\01-PartyFlow主系统\03-使用说明.docx')

modifications = []

# 优化段落51-55的操作步骤描述
# 段落51
p = doc.paragraphs[51]
text = p.text.strip()
if '在导航栏切换到导入页面，点击文件选择控件' in text:
    p.text = '· 在导航栏点击"导入"按钮，进入文件导入页面；'
    modifications.append('段落51: 优化操作步骤描述')

# 段落52
p = doc.paragraphs[52]
text = p.text.strip()
if '在系统文件对话框中选择一个或多个待处理 Excel 文件并确认' in text:
    p.text = '· 在系统文件对话框中选择一个或多个待处理的 Excel 文件，点击"打开"按钮确认；'
    modifications.append('段落52: 优化操作步骤描述')

# 段落53
p = doc.paragraphs[53]
text = p.text.strip()
if '等待系统读取文件并自动识别模板类型，观察列表中的识别结果' in text:
    p.text = '· 等待系统读取文件并自动识别模板类型，查看列表中的识别结果、记录数和提示信息；'
    modifications.append('段落53: 优化操作步骤描述')

# 段落55
p = doc.paragraphs[55]
text = p.text.strip()
if '导入成功后，可继续执行校验流程，或返回列表继续补充其他文件' in text:
    p.text = '· 导入成功后，可继续执行校验流程，或返回列表添加其他文件。'
    modifications.append('段落55: 优化操作步骤描述')

# 保存
doc.save(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\01-PartyFlow主系统\03-使用说明.docx')

print(f'完成 {len(modifications)} 处优化:')
for m in modifications:
    print(f'  - {m}')
