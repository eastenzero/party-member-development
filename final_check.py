#!/usr/bin/env python3
"""
最终检查脚本 - 验证所有文档符合软著编写规范
"""

from docx import Document
import re
import os

def check_document(docx_path, doc_name):
    """检查单个文档"""
    print(f'\n{"="*60}')
    print(f'检查文档: {doc_name}')
    print('='*60)
    
    doc = Document(docx_path)
    
    # 统计信息
    total_paragraphs = len(doc.paragraphs)
    
    # 收集图片信息
    figures = []
    for i, p in enumerate(doc.paragraphs):
        text = p.text.strip()
        if text.startswith('图') and not text.startswith('如图'):
            match = re.match(r'图(\d+)-(\d+)\s+(.+)', text)
            if match:
                chapter, num, desc = match.groups()
                figures.append({
                    'idx': i,
                    'chapter': int(chapter),
                    'num': int(num),
                    'desc': desc,
                    'text': text
                })
    
    # 检查每个图片是否有引用
    missing_refs = []
    has_refs = []
    
    for fig in figures:
        found_ref = False
        for j in range(fig['idx']-1, max(0, fig['idx']-5), -1):
            prev_text = doc.paragraphs[j].text.strip()
            if prev_text and not prev_text.startswith('图') and len(prev_text) > 5:
                # 检查引用格式
                expected_ref = f"图{fig['chapter']}-{fig['num']}"
                if ('如图' in prev_text or '见图' in prev_text) and '所示' in prev_text:
                    if expected_ref in prev_text or f"图{fig['chapter']}-{fig['num']}" in prev_text:
                        found_ref = True
                        has_refs.append(fig)
                        break
        if not found_ref:
            missing_refs.append(fig)
    
    # 输出结果
    print(f'\n文档统计:')
    print(f'  - 总段落数: {total_paragraphs}')
    print(f'  - 图片数量: {len(figures)}')
    print(f'  - 有引用: {len(has_refs)}')
    print(f'  - 缺少引用: {len(missing_refs)}')
    
    if missing_refs:
        print(f'\n缺少引用的图片:')
        for fig in missing_refs:
            print(f'  - {fig["text"]} (段落{fig["idx"]})')
    else:
        print('\n✅ 所有图片都有引用！')
    
    # 检查编号连续性
    chapter_figs = {}
    for fig in figures:
        ch = fig['chapter']
        if ch not in chapter_figs:
            chapter_figs[ch] = []
        chapter_figs[ch].append(fig['num'])
    
    print(f'\n章节图片分布:')
    for ch in sorted(chapter_figs.keys()):
        nums = sorted(chapter_figs[ch])
        expected = list(range(1, len(nums)+1))
        if nums == expected:
            print(f'  - 第{ch}章: {len(nums)}张图片 ✅')
        else:
            print(f'  - 第{ch}章: {len(nums)}张图片 (编号不连续: {nums})')
    
    # 检查截断的句子
    truncated = []
    for i, p in enumerate(doc.paragraphs):
        text = p.text.strip()
        if not text or text.startswith('图') or text.startswith('·') or text.startswith('1.') or text.startswith('2.'):
            continue
        # 检查是否以逗号或未完成词结尾
        if text.endswith(('如图', '如图5-', '如图6-', '如图7-', '如图8-', '如图9-', 
                          '如图10-', '如图11-', '如图12-', '如图13-', '如图14-',
                          '如图15-', '如图16-', '如图17-', '如图18-', '如图19-',
                          '工作看板', '日常办公', '基层填报表格', '可视化问',
                          '建议把软件', '如果用户', '学院级', '，', ',')):
            truncated.append((i, text[-30:]))
    
    if truncated:
        print(f'\n可能的截断句子 ({len(truncated)}处):')
        for i, preview in truncated[:5]:
            print(f'  - 段落{i}: ...{preview}')
        if len(truncated) > 5:
            print(f'  ... 还有 {len(truncated)-5} 处')
    else:
        print('\n✅ 未发现明显截断句子')
    
    return len(missing_refs) == 0 and len(truncated) == 0

# 检查所有文档
base_dir = r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号'

docs = [
    ('01-PartyFlow主系统', '03-使用说明.docx'),
    ('02-数据脱敏工具', '03-使用说明.docx'),
    ('03-拆分归档工具', '03-使用说明.docx'),
]

all_pass = True
for module, filename in docs:
    doc_path = os.path.join(base_dir, module, filename)
    if os.path.exists(doc_path):
        result = check_document(doc_path, f'{module}/{filename}')
        all_pass = all_pass and result
    else:
        print(f'\n❌ 文件不存在: {doc_path}')
        all_pass = False

print('\n' + '='*60)
if all_pass:
    print('✅ 所有文档检查通过！')
else:
    print('⚠️ 部分文档需要进一步检查')
print('='*60)
