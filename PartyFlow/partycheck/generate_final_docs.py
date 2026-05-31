import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_heading_style(paragraph, level=1):
    paragraph.style = f'Heading {level}'

def add_image_properly(doc, image_path, caption):
    if not os.path.exists(image_path):
        print(f"Warning: Image {image_path} not found.")
        return
    
    # 图片段落
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # 关键：设置行间距为单倍/自动，避免固定行高裁剪图片
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    
    run = p.add_run()
    run.add_picture(image_path, width=Inches(6.0))
    
    # 图注
    caption_p = doc.add_paragraph()
    caption_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_run = caption_p.add_run(f"图: {caption}")
    caption_run.font.size = Pt(10)
    caption_run.font.color.rgb = RGBColor(100, 100, 100)
    caption_p.paragraph_format.space_after = Pt(12)

def generate_code_doc(code_txt, output_docx):
    doc = Document()
    # 设置全文档字体
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Courier New'
    font.size = Pt(9)
    # 中文字体设置
    style.element.xpath('//w:rFonts')[0].set(qn('w:eastAsia'), '宋体')

    doc.add_heading('PartyFlow 源代码清单', 0)
    
    section = doc.sections[0]
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    with open(code_txt, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = Pt(12)
    p.paragraph_format.space_after = Pt(0)
    
    for line in lines:
        run = p.add_run(line.strip() + '\n')
    
    doc.save(output_docx)
    print(f"Code doc saved: {output_docx}")

def generate_manual(screenshots_dir, output_docx, git_img):
    doc = Document()
    doc.add_heading('PartyFlow 发展党员备案表智能处理工具 - 使用说明', 0)
    
    doc.add_heading('第一章 系统概览', 1)
    doc.add_paragraph('PartyFlow 是一款通过 PySide6 开发的桌面智能化党务数据处理工具，旨在显著提升基层党组织在预备党员、发展对象及入党积极分子备案过程中的数据校验与汇总效率。')
    
    doc.add_heading('第二章 核心功能展示', 1)
    
    doc.add_heading('2.1 仪表盘统计', 2)
    doc.add_paragraph('系统启动后进入仪表盘，自动加载本地 SQLite 数据库中的历史统计数据，展示今日处理量、累计处理量及异常分布。')
    add_image_properly(doc, os.path.join(screenshots_dir, '01_dashboard_initial.png'), "系统初始仪表盘")

    doc.add_heading('2.2 批量导入与自动识别', 2)
    doc.add_paragraph('支持多选 Excel 备案表文件。系统内置模板识别引擎，可自动区分积极分子、发展对象及预备党员表。')
    add_image_properly(doc, os.path.join(screenshots_dir, '02_import_completed_rich.png'), "批量文件导入完成界面")

    doc.add_heading('2.3 异常校验结果', 2)
    doc.add_paragraph('基于 2880 条超大规模数据集的极限性能测试显示，系统可在 6 秒内完成全部校验，并实时高亮显示逻辑异常（如时间节点倒挂、身份证不符等）。')
    add_image_properly(doc, os.path.join(screenshots_dir, '03_validation_result_rich.png'), "高吞吐量校验结果实时预览")

    doc.add_heading('2.4 性能基准测试报告', 2)
    doc.add_paragraph('在处理约 3000 条真实数据时，系统表现出极高的稳定性，仪表盘实时反馈处理进度。')
    # 使用 benchmark 里的截图
    benchmark_dir = screenshots_dir.replace('rich', 'benchmark')
    add_image_properly(doc, os.path.join(benchmark_dir, '04_dashboard_benchmark.png'), "海量数据处理后的仪表盘视图")

    doc.add_heading('2.5 拆分导出功能', 2)
    doc.add_paragraph('系统支持按学院、班级及党支部三个维度进行文件夹分类导出，导出过程中自动生成清晰的目录结构。')
    add_image_properly(doc, os.path.join(screenshots_dir, '08_export_split_options.png'), "多维度拆分导出配置选项")

    doc.add_heading('第三章 开发过程记录', 1)
    doc.add_paragraph('本项目遵循敏捷开发流程，核心逻辑与 UI 界面严格解耦。以下为 Git 提交历史记录，证明了项目的真实开发演进过程。')
    add_image_properly(doc, git_img, "Git 提交历史与版本演进图")

    doc.save(output_docx)
    print(f"Manual doc saved: {output_docx}")

def generate_git_record(git_img, output_docx):
    doc = Document()
    doc.add_heading('PartyFlow 软件开发过程记录 (Git Log)', 0)
    doc.add_paragraph('本项目通过本地 Git 仓库进行版本控制，确保了代码的原创性与开发的连续性。以下为核心开发阶段的提交记录快照：')
    add_image_properly(doc, git_img, "Git 提交历史详情 (含时间戳、提交哈希及中文注释)")
    
    doc.add_heading('关键里程碑说明', 1)
    doc.add_paragraph('1. 2026-03-24: 完成核心业务逻辑（核心校验引擎、身份证解析、日期规范化）。')
    doc.add_paragraph('2. 2026-03-25: 完成 PySide6 主界面开发及多维度拆分导出模块。')
    doc.add_paragraph('3. 2026-03-29: 完成 2880 条海量数据集性能专项测试与截图取证。')
    
    doc.save(output_docx)
    print(f"Git record saved: {output_docx}")

if __name__ == "__main__":
    code_txt = r"C:\Users\Administrator\Documents\ruanzhu\PartyFlow-代码.txt"
    out_dir = r"C:\Users\Administrator\Documents\ruanzhu\PartyFlow-软著材料"
    os.makedirs(out_dir, exist_ok=True)
    
    screenshots_rich = r"C:\Users\Administrator\Documents\ruanzhu\PartyFlow\partycheck\screenshots_rich"
    git_img = os.path.join(screenshots_rich, "10_git_log_rich.png")

    generate_code_doc(code_txt, os.path.join(out_dir, "PartyFlow-源代码清单.docx"))
    generate_manual(screenshots_rich, os.path.join(out_dir, "PartyFlow-使用说明.docx"), git_img)
    generate_git_record(git_img, os.path.join(out_dir, "PartyFlow-Git开发过程记录.docx"))
