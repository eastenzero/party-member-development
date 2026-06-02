# coding: utf-8
"""
将项目规划 Markdown 批量导出为统一风格的 Word 文档。

输出路径：materials/docx/
- 高校发展党员工作进度追踪与督办平台-项目规划合订本.docx（合并版）
- 各章独立 Word：项目说明.docx + docs/01-11 的逐份 Word

样式约定：
- 一级标题（#）：黑体 16pt 加粗 居中
- 二级标题（##）：黑体 14pt 加粗
- 三级标题（###）：黑体 12pt 加粗
- 四级标题（####）：宋体 12pt 加粗
- 正文：宋体 小四（12pt） 1.5 倍行距 首行缩进 2 字符
- 列表项：宋体 小四（12pt） 1.5 倍行距 不缩进
- 表格：宋体 五号（10.5pt） 单倍行距 居中
- 代码块：Consolas / 宋体 10pt 顶格

依赖：python-docx
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

from docx import Document
from docx.document import Document as DocxDocument
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"
OUT_DIR = PROJECT_ROOT / "materials" / "docx"

PROJECT_TITLE = "高校发展党员工作进度追踪与督办平台"
SUBTITLE = "项目规划文档"
VERSION_LABEL = "版本：v0.2（2026-05-28 修订）"
AUTHOR_LABEL = "拟稿：项目组"

CN_HEADING_FONT = "黑体"
CN_BODY_FONT = "宋体"
CN_EMPH_FONT = "楷体"
EN_HEADING_FONT = "Calibri"
EN_BODY_FONT = "Times New Roman"
EN_MONO_FONT = "Consolas"


@dataclass
class Chapter:
    number: str  # 例如 "01"，封面/项目说明用空字符串
    title: str  # 例如 "产品定位与规划草案"
    md_path: Path
    out_filename: str  # 单章 Word 文件名


def set_run_font(run, *, cn: str, en: str, size_pt: float, bold: bool = False, color: RGBColor | None = None) -> None:
    run.font.name = en
    run.font.size = Pt(size_pt)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), en)
    rFonts.set(qn("w:hAnsi"), en)
    rFonts.set(qn("w:cs"), en)
    rFonts.set(qn("w:eastAsia"), cn)


def set_paragraph_basic(paragraph, *, alignment=None, line_spacing: float | None = 1.5,
                         space_before: float = 0, space_after: float = 0,
                         first_line_indent_chars: float = 0) -> None:
    pf = paragraph.paragraph_format
    if alignment is not None:
        paragraph.alignment = alignment
    if line_spacing is not None:
        pf.line_spacing = line_spacing
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if first_line_indent_chars:
        pPr = paragraph._element.get_or_add_pPr()
        ind = pPr.find(qn("w:ind"))
        if ind is None:
            ind = OxmlElement("w:ind")
            pPr.append(ind)
        ind.set(qn("w:firstLineChars"), str(int(first_line_indent_chars * 100)))
        ind.set(qn("w:firstLine"), "0")


def add_page_break(doc: DocxDocument) -> None:
    p = doc.add_paragraph()
    run = p.add_run()
    run.add_break(WD_BREAK.PAGE)


def add_blank_line(doc: DocxDocument, size_pt: float = 12) -> None:
    p = doc.add_paragraph()
    set_paragraph_basic(p, line_spacing=1.0)
    run = p.add_run("")
    set_run_font(run, cn=CN_BODY_FONT, en=EN_BODY_FONT, size_pt=size_pt)


def configure_document(doc: DocxDocument) -> None:
    # 页面：A4，常规边距
    section = doc.sections[0]
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.18)
    section.right_margin = Cm(3.18)

    # 默认 Normal 样式
    style = doc.styles["Normal"]
    style.font.name = EN_BODY_FONT
    style.font.size = Pt(12)
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), EN_BODY_FONT)
    rFonts.set(qn("w:hAnsi"), EN_BODY_FONT)
    rFonts.set(qn("w:cs"), EN_BODY_FONT)
    rFonts.set(qn("w:eastAsia"), CN_BODY_FONT)
    pf = style.paragraph_format
    pf.line_spacing = 1.5
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)


def add_heading(doc: DocxDocument, level: int, text: str) -> None:
    config = {
        1: dict(size=16, alignment=WD_ALIGN_PARAGRAPH.CENTER, before=18, after=12, font=CN_HEADING_FONT, en=EN_HEADING_FONT, bold=True),
        2: dict(size=14, alignment=WD_ALIGN_PARAGRAPH.LEFT, before=14, after=8, font=CN_HEADING_FONT, en=EN_HEADING_FONT, bold=True),
        3: dict(size=12, alignment=WD_ALIGN_PARAGRAPH.LEFT, before=10, after=6, font=CN_HEADING_FONT, en=EN_HEADING_FONT, bold=True),
        4: dict(size=12, alignment=WD_ALIGN_PARAGRAPH.LEFT, before=8, after=4, font=CN_BODY_FONT, en=EN_BODY_FONT, bold=True),
    }.get(level, dict(size=12, alignment=WD_ALIGN_PARAGRAPH.LEFT, before=6, after=2, font=CN_BODY_FONT, en=EN_BODY_FONT, bold=True))

    p = doc.add_paragraph()
    set_paragraph_basic(p,
                        alignment=config["alignment"],
                        line_spacing=1.4,
                        space_before=config["before"],
                        space_after=config["after"])
    run = p.add_run(text)
    set_run_font(run, cn=config["font"], en=config["en"], size_pt=config["size"], bold=config["bold"])


INLINE_PATTERN = re.compile(r"(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)")


def add_inline_runs(paragraph, text: str, *, base_size: float = 12.0) -> None:
    """支持简单的 `code`、**bold**、*italic* 行内格式。"""
    pos = 0
    for match in INLINE_PATTERN.finditer(text):
        start, end = match.span()
        if start > pos:
            run = paragraph.add_run(text[pos:start])
            set_run_font(run, cn=CN_BODY_FONT, en=EN_BODY_FONT, size_pt=base_size)
        token = match.group(0)
        if token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, cn=CN_BODY_FONT, en=EN_MONO_FONT, size_pt=base_size - 1)
        elif token.startswith("**") and token.endswith("**"):
            run = paragraph.add_run(token[2:-2])
            set_run_font(run, cn=CN_HEADING_FONT, en=EN_BODY_FONT, size_pt=base_size, bold=True)
        elif token.startswith("*") and token.endswith("*"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, cn=CN_EMPH_FONT, en=EN_BODY_FONT, size_pt=base_size)
            run.italic = True
        pos = end
    if pos < len(text):
        run = paragraph.add_run(text[pos:])
        set_run_font(run, cn=CN_BODY_FONT, en=EN_BODY_FONT, size_pt=base_size)


def add_body_paragraph(doc: DocxDocument, text: str) -> None:
    p = doc.add_paragraph()
    set_paragraph_basic(p, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.5,
                        space_before=0, space_after=4, first_line_indent_chars=2)
    add_inline_runs(p, text, base_size=12.0)


def add_list_item(doc: DocxDocument, text: str, *, level: int = 0, ordered_marker: str | None = None) -> None:
    p = doc.add_paragraph()
    set_paragraph_basic(p, alignment=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5,
                        space_before=0, space_after=2)
    pPr = p._element.get_or_add_pPr()
    ind = pPr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        pPr.append(ind)
    ind.set(qn("w:leftChars"), str(200 + level * 200))
    ind.set(qn("w:left"), "0")

    marker = ordered_marker if ordered_marker is not None else ("• " if level == 0 else "◦ ")
    run = p.add_run(marker)
    set_run_font(run, cn=CN_BODY_FONT, en=EN_BODY_FONT, size_pt=12)
    add_inline_runs(p, text, base_size=12.0)


def add_code_block(doc: DocxDocument, lines: Sequence[str]) -> None:
    p = doc.add_paragraph()
    set_paragraph_basic(p, alignment=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.2,
                        space_before=4, space_after=4)
    pPr = p._element.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F2F2F2")
    pPr.append(shd)
    ind = OxmlElement("w:ind")
    ind.set(qn("w:leftChars"), "200")
    ind.set(qn("w:left"), "0")
    pPr.append(ind)
    for idx, line in enumerate(lines):
        if idx > 0:
            run = p.add_run()
            run.add_break()
        run = p.add_run(line if line else " ")
        set_run_font(run, cn=CN_BODY_FONT, en=EN_MONO_FONT, size_pt=10)


def shade_table_cell(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def set_cell_borders(cell) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        border = OxmlElement(f"w:{side}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:space"), "0")
        border.set(qn("w:color"), "808080")
        tcBorders.append(border)
    tcPr.append(tcBorders)


def add_markdown_table(doc: DocxDocument, header: List[str], rows: List[List[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True

    # 表头
    for col_idx, text in enumerate(header):
        cell = table.cell(0, col_idx)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.text = ""
        p = cell.paragraphs[0]
        set_paragraph_basic(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.15,
                            space_before=2, space_after=2)
        run = p.add_run(text.strip())
        set_run_font(run, cn=CN_HEADING_FONT, en=EN_HEADING_FONT, size_pt=10.5, bold=True,
                     color=RGBColor(0xFF, 0xFF, 0xFF))
        shade_table_cell(cell, "8B1A1A")
        set_cell_borders(cell)
    # 内容行
    for row_idx, row in enumerate(rows, start=1):
        for col_idx in range(len(header)):
            text = row[col_idx] if col_idx < len(row) else ""
            cell = table.cell(row_idx, col_idx)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell.text = ""
            p = cell.paragraphs[0]
            set_paragraph_basic(p, alignment=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.2,
                                space_before=1, space_after=1)
            add_inline_runs(p, text.strip(), base_size=10.5)
            for run in p.runs:
                run.font.size = Pt(10.5)
            if row_idx % 2 == 0:
                shade_table_cell(cell, "F4F7FB")
            set_cell_borders(cell)


HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
ORDERED_LIST_RE = re.compile(r"^(\s*)(\d+)\.\s+(.*)$")
UNORDERED_LIST_RE = re.compile(r"^(\s*)[-*]\s+(.*)$")
CODE_FENCE_RE = re.compile(r"^```(.*)$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*[-:]+\s*(\|\s*[-:]+\s*)+\|?\s*$")


def parse_table_row(line: str) -> List[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [cell.strip() for cell in line.split("|")]


def render_markdown(doc: DocxDocument, md_text: str) -> None:
    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # 跳过 HTML 注释/空白
        if not stripped:
            add_blank_line(doc, size_pt=6)
            i += 1
            continue

        # 代码围栏
        m_code = CODE_FENCE_RE.match(stripped)
        if m_code:
            i += 1
            buf: List[str] = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            add_code_block(doc, buf)
            continue

        # 表格：当前行包含 | 且下一行是分隔
        if "|" in stripped and i + 1 < len(lines) and TABLE_SEP_RE.match(lines[i + 1]):
            header = parse_table_row(lines[i])
            i += 2
            rows: List[List[str]] = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append(parse_table_row(lines[i]))
                i += 1
            add_markdown_table(doc, header, rows)
            continue

        m_h = HEADING_RE.match(stripped)
        if m_h:
            level = len(m_h.group(1))
            text = m_h.group(2).strip()
            add_heading(doc, level, text)
            i += 1
            continue

        m_ol = ORDERED_LIST_RE.match(line)
        if m_ol:
            indent = len(m_ol.group(1))
            level = indent // 2
            number = m_ol.group(2)
            text = m_ol.group(3)
            add_list_item(doc, text, level=level, ordered_marker=f"{number}. ")
            i += 1
            continue

        m_ul = UNORDERED_LIST_RE.match(line)
        if m_ul:
            indent = len(m_ul.group(1))
            level = indent // 2
            text = m_ul.group(2)
            add_list_item(doc, text, level=level)
            i += 1
            continue

        # 普通段落（合并连续非空行）
        buf_lines = [stripped]
        j = i + 1
        while j < len(lines):
            nxt = lines[j].strip()
            if not nxt:
                break
            if HEADING_RE.match(nxt) or ORDERED_LIST_RE.match(lines[j]) or UNORDERED_LIST_RE.match(lines[j]):
                break
            if "|" in nxt and j + 1 < len(lines) and TABLE_SEP_RE.match(lines[j + 1]):
                break
            buf_lines.append(nxt)
            j += 1
        merged = " ".join(buf_lines)
        add_body_paragraph(doc, merged)
        i = j


def write_cover(doc: DocxDocument, *, chapter_label: str, chapter_title: str) -> None:
    add_blank_line(doc, size_pt=24)
    add_blank_line(doc, size_pt=24)

    p = doc.add_paragraph()
    set_paragraph_basic(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.4, space_after=18)
    run = p.add_run(PROJECT_TITLE)
    set_run_font(run, cn=CN_HEADING_FONT, en=EN_HEADING_FONT, size_pt=26, bold=True)

    p = doc.add_paragraph()
    set_paragraph_basic(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.4, space_after=12)
    run = p.add_run(chapter_label)
    set_run_font(run, cn=CN_HEADING_FONT, en=EN_HEADING_FONT, size_pt=18, bold=True,
                 color=RGBColor(0x8B, 0x1A, 0x1A))

    if chapter_title:
        p = doc.add_paragraph()
        set_paragraph_basic(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.4, space_after=24)
        run = p.add_run(chapter_title)
        set_run_font(run, cn=CN_EMPH_FONT, en=EN_BODY_FONT, size_pt=16)

    add_blank_line(doc, size_pt=24)
    add_blank_line(doc, size_pt=24)
    add_blank_line(doc, size_pt=24)

    for label in (VERSION_LABEL, AUTHOR_LABEL, "适用：软著申报与项目交付审阅"):
        p = doc.add_paragraph()
        set_paragraph_basic(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=4)
        run = p.add_run(label)
        set_run_font(run, cn=CN_BODY_FONT, en=EN_BODY_FONT, size_pt=12)


def write_overview_chapter(doc: DocxDocument, *, with_cover_page_break: bool) -> None:
    """合订本里第一章：项目说明（融合 README + task_plan + findings 关键内容）。"""
    add_heading(doc, 1, "项目说明")
    add_body_paragraph(doc,
        "本项目拟建设一套面向高校党委组织部、学院党委（党总支）和基层党支部的"
        "“高校发展党员工作进度追踪与督办平台”，重点体现人员台账、流程进度、"
        "逾期督办、学院对比、合规自查和报表导出能力。本文档为项目规划合订本，"
        "汇总产品定位、UI 设计系统、功能模块与 MVP 边界、技术架构与开发路线、"
        "信息架构与页面结构、角色权限与登录方案、数据模型与模拟数据规划、"
        "规则口径与预警策略、报表导出与后端服务方案、软著材料规划及开发任务拆解共 11 章。")

    add_heading(doc, 2, "一、项目命名与背景")
    add_body_paragraph(doc,
        "经与指导老师沟通后，软件名称由“发展党员全流程智能督导管理平台”调整为"
        "“高校发展党员工作进度追踪与督办平台”，以加大本项目与同期其他软著之间的差异化，"
        "并更准确地体现“进度追踪 + 督办闭环”的核心定位。")

    add_heading(doc, 2, "二、阶段计划摘要")
    add_markdown_table(
        doc,
        ["阶段", "状态", "目标", "主要产出"],
        [
            ["P0 工程初始化", "已完成", "建立第二份软著专用目录与规划文件", "README、task_plan、findings、progress"],
            ["P1 设计系统与应用骨架", "已完成", "完成登录、菜单、权限、首页骨架", "前端工程、登录页、应用骨架、最小后端"],
            ["P2 模拟数据与规则计算", "已完成", "建立学院/支部/人员/流程/规则数据", "8 学院、24 支部、180 人员、5 阶段、25 节点"],
            ["P3 交互增强与导出联调", "进行中", "筛选交互、人员详情、Excel 导出真实联调", "筛选/详情/导出按钮、截图清单与说明书要点"],
            ["P4 软著材料生成", "进行中", "形成说明书、代码文档、截图与申请表内容", "本规划合订本、截图与说明书素材"],
            ["P5 检查与归档", "待开始", "自检差异化、可运行性、材料完整性", "最终归档包"],
        ],
    )

    add_heading(doc, 2, "三、核心要点")
    bullets = [
        "面向场景：高校党委组织部、学院党委（党总支）、基层党支部等党务管理场景。",
        "核心模块：首页驾驶舱、人员台账、全流程追踪、逾期督办、学院对比、合规自查、报表导出、规则配置、角色权限。",
        "流程粒度：5 大阶段、25 个流程节点（节点数依据校内规则可配置）。",
        "演示数据：8 个学院、24 个党支部、约 180 名人员，覆盖正常、提醒、预警、逾期等状态。",
        "规则口径：真实规定 + 校内配置，预警阈值、材料清单、统计口径、节点数量均可校内配置。",
        "技术栈：React + Vite + TypeScript + Tailwind CSS + shadcn/ui + Recharts；后端 FastAPI + openpyxl 提供 Excel 报表导出。",
        "差异化：相对第一份“材料审校/备案表处理”项目，第二份突出“进度追踪与督办”定位与 Web 管理平台表达。",
    ]
    for item in bullets:
        add_list_item(doc, item)

    if with_cover_page_break:
        add_page_break(doc)


def collect_chapters() -> List[Chapter]:
    chapters: List[Chapter] = []
    for path in sorted(DOCS_DIR.glob("*.md")):
        # 文件名格式：01_产品定位与规划草案.md
        m = re.match(r"^(\d{2})_(.+)\.md$", path.name)
        if not m:
            continue
        number = m.group(1)
        title = m.group(2)
        chapters.append(Chapter(
            number=number,
            title=title,
            md_path=path,
            out_filename=f"{number}_{title}.docx",
        ))
    return chapters


def render_chapter_into(doc: DocxDocument, chapter: Chapter, *, demote_first_heading: bool = False) -> None:
    md_text = chapter.md_path.read_text(encoding="utf-8")
    if demote_first_heading:
        # 把首个一级标题转为二级，避免合订本中有多个一级标题
        lines = md_text.splitlines()
        for idx, line in enumerate(lines):
            if line.startswith("# ") and not line.startswith("## "):
                lines[idx] = "## " + line[2:]
                break
        md_text = "\n".join(lines)
    render_markdown(doc, md_text)


def build_combined_doc() -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_document(doc)

    write_cover(doc, chapter_label="项目规划合订本", chapter_title=SUBTITLE)
    add_page_break(doc)

    write_overview_chapter(doc, with_cover_page_break=True)

    chapters = collect_chapters()
    for idx, chapter in enumerate(chapters):
        # 合订本中，每章顶部插入“第 X 章 ...”大标题
        chinese_index = f"第{int(chapter.number)}章"
        add_heading(doc, 1, f"{chinese_index}  {chapter.title}")
        render_chapter_into(doc, chapter, demote_first_heading=True)
        if idx != len(chapters) - 1:
            add_page_break(doc)

    out_path = OUT_DIR / f"{PROJECT_TITLE}-项目规划合订本.docx"
    doc.save(out_path)
    return out_path


def build_overview_only_doc() -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_document(doc)
    write_cover(doc, chapter_label="项目说明", chapter_title="基础情况、阶段计划与核心要点")
    add_page_break(doc)
    write_overview_chapter(doc, with_cover_page_break=False)
    out_path = OUT_DIR / "00_项目说明.docx"
    doc.save(out_path)
    return out_path


def build_chapter_doc(chapter: Chapter) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_document(doc)
    chapter_label = f"第{int(chapter.number)}章"
    write_cover(doc, chapter_label=chapter_label, chapter_title=chapter.title)
    add_page_break(doc)
    render_chapter_into(doc, chapter, demote_first_heading=False)
    out_path = OUT_DIR / chapter.out_filename
    doc.save(out_path)
    return out_path


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"输出目录：{OUT_DIR}")

    overview_path = build_overview_only_doc()
    print(f"  生成项目说明：{overview_path.name}")

    chapters = collect_chapters()
    for chapter in chapters:
        out_path = build_chapter_doc(chapter)
        print(f"  生成章节：{out_path.name}")

    combined = build_combined_doc()
    print(f"  生成合订本：{combined.name}")

    print("完成。")


if __name__ == "__main__":
    main()
