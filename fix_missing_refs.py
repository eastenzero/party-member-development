#!/usr/bin/env python3
"""
修复缺少引用的图片
"""

from docx import Document

# 修复 PartyFlow 主系统文档
doc = Document(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\01-PartyFlow主系统\03-使用说明.docx')

modifications = []

# 图9-1 (段落74) - 在段落70-73之间添加引用
# 段落72末尾添加
p = doc.paragraphs[72]
text = p.text.strip()
if text and '如图' not in text and '问题清单' in text:
    if text.endswith('沟通。'):
        p.text = text[:-1] + '，问题清单页面如图9-1所示。'
        modifications.append('段落72: 添加图9-1引用')

# 图9-2 (段落76) - 在段落70添加引用
p = doc.paragraphs[70]
text = p.text.strip()
if text and '如图9-2所示' in text:
    # 已有引用
    pass
elif text and '展开人工复审' in text:
    p.text = text + '，问题列表基础视图如图9-2所示。'
    modifications.append('段落70: 添加图9-2引用')

# 图11-2 (段落93) - 在段落88-92之间
# 段落89已有图11-3引用，段落88有图11-1引用，需要在92添加图11-2引用
p = doc.paragraphs[92]
text = p.text.strip()
if not text or text == '':
    p.text = '拆分导出选项设置如图11-2所示。'
    modifications.append('段落92: 添加图11-2引用')

# 图11-3 (段落95) - 在段落89已有图11-3引用，无需重复

# 图12-2 (段落112) - 在段落106-111之间
# 段落106已有图12-2引用

# 图13-2 (段落119) - 在段落114-118之间
# 段落114已有图13-2引用

# 图13-3 (段落121) - 在段落115-120之间
# 段落115已有图13-1引用，段落120有图13-4引用
# 需要在118添加图13-3引用
p = doc.paragraphs[118]
text = p.text.strip()
if text and '如图' not in text and '统计' in text:
    p.text = text + '，性能测试后首页统计如图13-3所示。'
    modifications.append('段落118: 添加图13-3引用')

# 保存
doc.save(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\01-PartyFlow主系统\03-使用说明.docx')

print(f'PartyFlow主系统: 完成 {len(modifications)} 处修复')
for m in modifications:
    print(f'  - {m}')

# 修复数据脱敏工具文档
doc2 = Document(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\02-数据脱敏工具\03-使用说明.docx')

modifications2 = []

# 图6-1 (段落27) - 在段落25-26之间添加引用
p = doc2.paragraphs[26]
text = p.text.strip()
if text and '如图' not in text and '下图用于辅助说明' in text:
    p.text = text + '脱敏样本测试结果如图6-1所示。'
    modifications2.append('段落26: 添加图6-1引用')

# 保存
doc2.save(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\02-数据脱敏工具\03-使用说明.docx')

print(f'\n数据脱敏工具: 完成 {len(modifications2)} 处修复')
for m in modifications2:
    print(f'  - {m}')
