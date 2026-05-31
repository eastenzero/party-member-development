#!/usr/bin/env python3
"""
PartyFlow 主系统文档 - 综合性优化
按照软著文档编写规范进行全面优化
"""

from docx import Document

doc = Document(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\01-PartyFlow主系统\03-使用说明.docx')

modifications = []

# ==================== 第1章 编写说明 ====================
# 段落5: 优化开头描述
p = doc.paragraphs[5]
text = p.text.strip()
if text.startswith('本说明书面向') and '文档按照真实操作顺序' in text:
    if text.endswith('文档按照真实操作顺序'):
        p.text = text + '组织内容，便于使用人员按步骤操作。'
        modifications.append('段落5: 补充完整句子')

# 段落6: 优化功能定位描述
p = doc.paragraphs[6]
text = p.text.strip()
if '系统的功能定位并非替代 Excel 进行任意编辑' in text:
    if text.endswith('分类导出，'):
        p.text = text + '辅助使用人员高效完成数据合规性审查。'
        modifications.append('段落6: 补充完整句子')

# ==================== 第3章 运行环境 ====================
# 段落14: 优化启动描述
p = doc.paragraphs[14]
text = p.text.strip()
if '若用户直接使用已打包的可执行文' in text:
    if text.endswith('可执行文'):
        p.text = text + '件，则无需单独安装 Python 环境。'
        modifications.append('段落14: 补充完整句子')

# ==================== 第5章 首页仪表盘 ====================
# 段落30: 已修复

# 段落36: 优化操作步骤
p = doc.paragraphs[36]
text = p.text.strip()
if text == '· 启动程序后等待首页卡片加载完成，确认统计区域已正常显示。':
    p.text = '· 启动软件后等待首页卡片加载完成，确认统计区域已正常显示；'
    modifications.append('段落36: 统一术语')

# 段落39: 优化描述
p = doc.paragraphs[39]
text = p.text.strip()
if text.endswith('此时系统首页显示如图5-2所示。') and '确认本次任务已经写入日志数据库' in text:
    # 这句话已经完整，但可能需要调整语序
    pass

# ==================== 第6章 文件导入 ====================
# 段落43: 优化描述
p = doc.paragraphs[43]
text = p.text.strip()
if '用户可以一次选择一个或多个 Excel 文件' in text and text.endswith('模板类型，'):
    p.text = text + '导入流程界面如图6-1所示。'
    modifications.append('段落43: 添加引用')

# ==================== 第9章 问题清单 ====================
# 段落70: 优化描述
p = doc.paragraphs[70]
text = p.text.strip()
if '如图9-2所示' in text and '规则依据展开人工复审' in text:
    # 检查是否完整
    if not text.endswith('。'):
        p.text = text + '。'
        modifications.append('段落70: 补充句号')

# ==================== 第11章 导出结果 ====================
# 段落87: 优化描述
p = doc.paragraphs[87]
text = p.text.strip()
if '如图11-2所示' in text and '则可再执行拆分导出' in text:
    if not text.endswith('。'):
        p.text = text + '。'
        modifications.append('段落87: 补充句号')

# 段落88: 优化描述
p = doc.paragraphs[88]
text = p.text.strip()
if '如图11-1所示' in text and '尤为高效' in text:
    if not text.endswith('。'):
        p.text = text + '。'
        modifications.append('段落88: 补充句号')

# ==================== 第12章 统计日志 ====================
# 段落106: 优化描述
p = doc.paragraphs[106]
text = p.text.strip()
if '如图12-2所示' in text and '统计日志页面展示' in text:
    if not text.endswith('。'):
        p.text = text + '。'
        modifications.append('段落106: 补充句号')

# 段落107: 优化描述
p = doc.paragraphs[107]
text = p.text.strip()
if '如图12-1所示' in text and '减少了多少人工审查压力' in text:
    if not text.endswith('。'):
        p.text = text + '。'
        modifications.append('段落107: 补充句号')

# ==================== 第13章 性能基准 ====================
# 段落114: 优化描述
p = doc.paragraphs[114]
text = p.text.strip()
if text.endswith('大规模任务的反馈能力，'):
    p.text = text + '测试截图如图13-2所示。'
    modifications.append('段落114: 补充引用')

# 段落115: 优化描述
p = doc.paragraphs[115]
text = p.text.strip()
if text.endswith('学院级'):
    p.text = text + '或年级级汇总表的初审任务，相关界面如图13-1所示。'
    modifications.append('段落115: 补充引用')

# ==================== 第21章 界面元素详解 ====================
# 段落176: 优化描述
p = doc.paragraphs[176]
text = p.text.strip()
if '导入页最核心的控件是文件选择入口和结果列表' in text:
    if text.endswith('记录数，'):
        p.text = text + '导入完成界面如图21-2所示。'
        modifications.append('段落176: 补充引用')

# 段落177: 优化描述
p = doc.paragraphs[177]
text = p.text.strip()
if '导入结果中的文件名列有助于对照原始收表目录' in text:
    if text.endswith('异常信息，'):
        p.text = text + '识别结果如图21-3所示。'
        modifications.append('段落177: 补充引用')

# 段落189: 优化描述
p = doc.paragraphs[189]
text = p.text.strip()
if '若学院数据量较大' in text and '如图21-4所示' in text:
    if not text.endswith('。'):
        p.text = text + '。'
        modifications.append('段落189: 补充句号')

# 段落195: 优化描述
p = doc.paragraphs[195]
text = p.text.strip()
if '输出目录建议设置为独立文件夹' in text and '如图21-5所示' in text:
    if not text.endswith('。'):
        p.text = text + '。'
        modifications.append('段落195: 补充句号')

# 段落200: 优化描述
p = doc.paragraphs[200]
text = p.text.strip()
if '统计日志页面用于查看历史处理记录' in text and '如图21-6所示' in text:
    if not text.endswith('。'):
        p.text = text + '。'
        modifications.append('段落200: 补充句号')

# ==================== 第25章 操作案例 ====================
# 段落320: 优化描述
p = doc.paragraphs[320]
text = p.text.strip()
if '打开问题清单页' in text and '如图25-2所示' in text:
    if not text.endswith('。'):
        p.text = text + '。'
        modifications.append('段落320: 补充句号')

# 段落337: 优化描述
p = doc.paragraphs[337]
text = p.text.strip()
if '确认严重错误显著减少后' in text and '如图25-3所示' in text:
    if not text.endswith('。'):
        p.text = text + '。'
        modifications.append('段落337: 补充句号')

# 段落443: 优化描述
p = doc.paragraphs[443]
text = p.text.strip()
if '建议以"年份-批次-表格类型"为一级目录' in text:
    if text.endswith('截图取证"为二级目录存储，'):
        p.text = text + '导出目录结构如图31-1所示。'
        modifications.append('段落443: 补充引用')

# 保存
doc.save(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\01-PartyFlow主系统\03-使用说明.docx')

print(f'完成 {len(modifications)} 处优化:')
for m in modifications:
    print(f'  - {m}')
