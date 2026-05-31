from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "软著补充项目思路"
DOCS = [
    (
        OUT_DIR / "第二份软著-发展党员全流程智能督导管理平台-项目思路.md",
        OUT_DIR / "第二份软著-发展党员全流程智能督导管理平台-项目思路.docx",
        "发展党员全流程智能督导管理平台",
    ),
    (
        OUT_DIR / "第三份软著-高校入党积极分子个性化评价与推优辅助系统-项目思路.md",
        OUT_DIR / "第三份软著-高校入党积极分子个性化评价与推优辅助系统-项目思路.docx",
        "高校入党积极分子个性化评价与推优辅助系统",
    ),
]

HEADER_COLOR = RGBColor(31, 78, 121)
BODY_COLOR = RGBColor(31, 31, 31)
SUBTLE_COLOR = RGBColor(99, 99, 99)


def set_font(run, name: str = "宋体", size: float = 12, bold: bool = False, color: RGBColor | None = None) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color


def set_paragraph_font(paragraph, name: str = "宋体", size: float = 12, bold: bool = False, color: RGBColor | None = None) -> None:
    for run in paragraph.runs:
        set_font(run, name, size, bold, color)


def strip_markdown(text: str) -> str:
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"`(.*?)`", r"\1", text)
    return text.strip()


def configure_document(doc: Document, title: str) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.35
    normal.paragraph_format.space_after = Pt(6)

    for level in (1, 2, 3):
        style = doc.styles[f"Heading {level}"]
        style.font.name = "微软雅黑"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        style.font.bold = True
        style.font.color.rgb = HEADER_COLOR
        style.paragraph_format.space_before = Pt(12 if level == 1 else 8)
        style.paragraph_format.space_after = Pt(6)
    doc.styles["Heading 1"].font.size = Pt(16)
    doc.styles["Heading 2"].font.size = Pt(14)
    doc.styles["Heading 3"].font.size = Pt(12.5)

    header = section.header.paragraphs[0]
    header.text = ""
    header.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = header.add_run(f"{title}｜软著项目思路 V1.0")
    set_font(run, "宋体", 9, False, SUBTLE_COLOR)

    footer = section.footer.paragraphs[0]
    footer.text = ""
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("软件著作权补充项目思路文档")
    set_font(run, "宋体", 9, False, SUBTLE_COLOR)


def add_title(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(strip_markdown(text))
    set_font(run, "微软雅黑", 20, True, HEADER_COLOR)
    p.paragraph_format.space_after = Pt(18)


def add_body_paragraph(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(24)
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(strip_markdown(text))
    set_font(run, "宋体", 12, False, BODY_COLOR)


def add_list_item(doc: Document, text: str, ordered: bool) -> None:
    style = "List Number" if ordered else "List Bullet"
    p = doc.add_paragraph(style=style)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(strip_markdown(text))
    set_font(run, "宋体", 12, False, BODY_COLOR)


def add_markdown_table(doc: Document, lines: list[str]) -> None:
    rows = []
    for line in lines:
        cells = [strip_markdown(cell) for cell in line.strip().strip("|").split("|")]
        if cells and not all(set(cell) <= {"-", ":", " "} for cell in cells):
            rows.append(cells)
    if not rows:
        return
    table = doc.add_table(rows=len(rows), cols=max(len(row) for row in rows))
    table.style = "Table Grid"
    for r_idx, row in enumerate(rows):
        for c_idx, value in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.text = value
            for paragraph in cell.paragraphs:
                set_paragraph_font(paragraph, "宋体", 10.5, r_idx == 0, BODY_COLOR)
    doc.add_paragraph()


def convert_markdown_to_docx(source: Path, target: Path, software_title: str) -> None:
    doc = Document()
    configure_document(doc, software_title)
    lines = source.read_text(encoding="utf-8").splitlines()
    table_buffer: list[str] = []

    for raw in lines:
        line = raw.strip()
        if not line:
            if table_buffer:
                add_markdown_table(doc, table_buffer)
                table_buffer = []
            continue
        if line.startswith("|") and line.endswith("|"):
            table_buffer.append(line)
            continue
        if table_buffer:
            add_markdown_table(doc, table_buffer)
            table_buffer = []
        if line.startswith("# "):
            add_title(doc, line[2:])
        elif line.startswith("## "):
            p = doc.add_heading(strip_markdown(line[3:]), level=1)
            set_paragraph_font(p, "微软雅黑", 16, True, HEADER_COLOR)
        elif line.startswith("### "):
            p = doc.add_heading(strip_markdown(line[4:]), level=2)
            set_paragraph_font(p, "微软雅黑", 14, True, HEADER_COLOR)
        elif re.match(r"^\d+\.\s+", line):
            add_list_item(doc, re.sub(r"^\d+\.\s+", "", line), True)
        elif line.startswith("- "):
            add_list_item(doc, line[2:], False)
        else:
            add_body_paragraph(doc, line)
    if table_buffer:
        add_markdown_table(doc, table_buffer)
    target.parent.mkdir(parents=True, exist_ok=True)
    doc.save(target)


def main() -> None:
    for source, target, title in DOCS:
        convert_markdown_to_docx(source, target, title)
        print(target)


if __name__ == "__main__":
    main()
