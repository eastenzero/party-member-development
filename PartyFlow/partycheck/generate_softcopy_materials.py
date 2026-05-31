from __future__ import annotations

import subprocess
import textwrap
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


VERSION = "V1.0"
SOFTWARE_NAME = "PartyFlow 发展党员备案表智能处理工具"

SCRIPT_PATH = Path(__file__).resolve()
APP_DIR = SCRIPT_PATH.parent
PROJECT_ROOT = APP_DIR.parent
WORKSPACE_DIR = PROJECT_ROOT.parent
OUTPUT_DIR = WORKSPACE_DIR / "PartyFlow-\u8f6f\u8457\u6750\u6599"
OUTPUT_DIR_NUMBERED = WORKSPACE_DIR / "\u8f6f\u8457\u6750\u6599" / "\u6700\u7ec8\u7ed3\u679c-\u5df2\u7f16\u53f7" / "01-PartyFlow\u4e3b\u7cfb\u7edf"
ASSET_DIR = OUTPUT_DIR / "assets"

SCREENSHOT_DIRS = {
    "basic": APP_DIR / "screenshots",
    "rich": APP_DIR / "screenshots_rich",
    "benchmark": APP_DIR / "screenshots_benchmark",
}

CODE_OUTPUT_TEXT = OUTPUT_DIR / "PartyFlow-\u6e90\u4ee3\u7801\u6e05\u5355.txt"
CODE_OUTPUT_DOCX = OUTPUT_DIR / "PartyFlow-\u6e90\u4ee3\u7801\u6e05\u5355.docx"
MANUAL_OUTPUT_DOCX = OUTPUT_DIR / "PartyFlow-\u4f7f\u7528\u8bf4\u660e.docx"
GIT_OUTPUT_DOCX = OUTPUT_DIR / "PartyFlow-Git\u5f00\u53d1\u8fc7\u7a0b\u8bb0\u5f55.docx"
INDEX_OUTPUT = OUTPUT_DIR / "README.md"

CODE_OUTPUT_TEXT_N = OUTPUT_DIR_NUMBERED / "02-\u6e90\u4ee3\u7801\u6e05\u5355.txt"
CODE_OUTPUT_DOCX_N = OUTPUT_DIR_NUMBERED / "02-\u6e90\u4ee3\u7801\u6e05\u5355.docx"
MANUAL_OUTPUT_DOCX_N = OUTPUT_DIR_NUMBERED / "03-\u4f7f\u7528\u8bf4\u660e.docx"
GIT_OUTPUT_DOCX_N = OUTPUT_DIR_NUMBERED / "01-Git\u5f00\u53d1\u8fc7\u7a0b\u8bb0\u5f55.docx"
INDEX_OUTPUT_N = OUTPUT_DIR_NUMBERED / "README.md"

HEADER_COLOR = RGBColor(31, 41, 55)
SUBTLE_COLOR = RGBColor(99, 102, 110)


@dataclass
class ScreenshotItem:
    key: str
    title: str
    caption: str
    path: Path


def ensure_dirs() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR_NUMBERED.mkdir(parents=True, exist_ok=True)


def resolve_writable_path(path: Path) -> Path:
    candidate = path
    index = 2
    while True:
        try:
            with open(candidate, "wb"):
                pass
            candidate.unlink(missing_ok=True)
            return candidate
        except PermissionError:
            candidate = path.with_name(f"{path.stem}-重生成{index}{path.suffix}")
            index += 1


def set_run_font(run, name: str, size: int, bold: bool = False, color: RGBColor | None = None) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("第 ")
    set_run_font(run, "宋体", 9)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    paragraph.add_run()._element.append(fld_begin)
    paragraph.add_run()._element.append(instr)
    paragraph.add_run()._element.append(fld_sep)
    paragraph.add_run("1")
    paragraph.add_run()._element.append(fld_end)

    tail = paragraph.add_run(" 页")
    set_run_font(tail, "宋体", 9)


def apply_header_footer(section) -> None:
    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hp.text = ""
    header_run = hp.add_run(f"{SOFTWARE_NAME} {VERSION}")
    set_run_font(header_run, "宋体", 9, color=SUBTLE_COLOR)

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.text = ""
    add_page_number(fp)


def set_document_defaults(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 2.0
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    for level in (1, 2, 3):
        style = doc.styles[f"Heading {level}"]
        style.font.name = "微软雅黑"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        style.font.bold = True
        style.font.color.rgb = HEADER_COLOR

    doc.styles["Heading 1"].font.size = Pt(16)
    doc.styles["Heading 2"].font.size = Pt(13)
    doc.styles["Heading 3"].font.size = Pt(11)


def configure_a4_section(section, *, portrait: bool = True) -> None:
    section.page_width = Inches(8.27) if portrait else Inches(11.69)
    section.page_height = Inches(11.69) if portrait else Inches(8.27)
    section.orientation = WD_ORIENT.PORTRAIT if portrait else WD_ORIENT.LANDSCAPE
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.6)
    section.left_margin = Inches(0.75 if portrait else 0.55)
    section.right_margin = Inches(0.75 if portrait else 0.55)
    apply_header_footer(section)


def load_rules() -> list[dict]:
    import json

    rule_path = APP_DIR / "infra" / "config" / "rules.json"
    return json.loads(rule_path.read_text(encoding="utf-8"))


def get_screenshot_items() -> dict[str, ScreenshotItem]:
    items = {
        "dashboard_initial": ScreenshotItem(
            "dashboard_initial",
            "系统首页仪表盘",
            "系统启动后进入首页仪表盘，展示累计处理量、异常分布和最近任务记录。",
            SCREENSHOT_DIRS["rich"] / "01_dashboard_initial.png",
        ),
        "import_complete": ScreenshotItem(
            "import_complete",
            "批量导入完成界面",
            "完成多文件导入后，系统自动识别模板类型并汇总记录条数。",
            SCREENSHOT_DIRS["rich"] / "02_import_completed_rich.png",
        ),
        "validation_result": ScreenshotItem(
            "validation_result",
            "校验结果总览",
            "校验完成后，系统展示总人数、异常数量、严重级别分布和逐条提示。",
            SCREENSHOT_DIRS["rich"] / "03_validation_result_rich.png",
        ),
        "issues_list": ScreenshotItem(
            "issues_list",
            "问题清单页面",
            "问题清单支持按严重程度、字段名称和记录对象进行定位与复核。",
            SCREENSHOT_DIRS["rich"] / "04_issues_list_rich.png",
        ),
        "export_page": ScreenshotItem(
            "export_page",
            "导出页面",
            "导出页面支持选择输出目录，并执行标准结果导出与拆分导出。",
            SCREENSHOT_DIRS["rich"] / "05_export_page_rich.png",
        ),
        "dashboard_after": ScreenshotItem(
            "dashboard_after",
            "任务执行后的仪表盘",
            "处理任务完成后，系统会在仪表盘中刷新累计处理量和统计卡片。",
            SCREENSHOT_DIRS["rich"] / "06_dashboard_rich.png",
        ),
        "stats_log": ScreenshotItem(
            "stats_log",
            "统计与日志页面",
            "统计日志页面用于查看历史任务、导出次数和异常分布情况。",
            SCREENSHOT_DIRS["rich"] / "07_stats_log_rich.png",
        ),
        "split_options": ScreenshotItem(
            "split_options",
            "拆分导出选项",
            "拆分导出支持按学院、班级和党支部三个维度构建目录树。",
            SCREENSHOT_DIRS["rich"] / "08_export_split_options.png",
        ),
        "dashboard_basic": ScreenshotItem(
            "dashboard_basic",
            "基础仪表盘视图",
            "基础截图用于说明默认布局和各统计卡片的位置关系。",
            SCREENSHOT_DIRS["basic"] / "01_dashboard.png",
        ),
        "import_empty": ScreenshotItem(
            "import_empty",
            "导入页空态",
            "导入页空态用于指导使用人员在正式导入前完成路径选择与文件检查。",
            SCREENSHOT_DIRS["basic"] / "02_import_page_empty.png",
        ),
        "rules_page": ScreenshotItem(
            "rules_page",
            "规则配置页面",
            "规则配置页面集中展示各类规则编码、规则说明和启用状态。",
            SCREENSHOT_DIRS["basic"] / "04_rules_config.png",
        ),
        "issues_basic": ScreenshotItem(
            "issues_basic",
            "问题列表基础视图",
            "基础问题列表展示了字段级异常定位和复核入口。",
            SCREENSHOT_DIRS["basic"] / "05_issues_list.png",
        ),
        "export_basic": ScreenshotItem(
            "export_basic",
            "基础导出视图",
            "基础导出视图用于说明标准结果文件和拆分文件的生成入口。",
            SCREENSHOT_DIRS["basic"] / "06_export_page.png",
        ),
        "stats_basic": ScreenshotItem(
            "stats_basic",
            "基础统计日志视图",
            "基础统计页体现了处理次数、处理量和最近执行记录的汇总方式。",
            SCREENSHOT_DIRS["basic"] / "07_stats_log.png",
        ),
        "benchmark_import": ScreenshotItem(
            "benchmark_import",
            "大数据量导入完成界面",
            "基准测试导入截图用于佐证系统对大规模真实数据的稳定处理能力。",
            SCREENSHOT_DIRS["benchmark"] / "02_import_completed_benchmark.png",
        ),
        "benchmark_validation": ScreenshotItem(
            "benchmark_validation",
            "大数据量校验结果",
            "性能测试中系统能够在可接受时间内完成批量校验并返回清晰结果。",
            SCREENSHOT_DIRS["benchmark"] / "03_validation_result_benchmark.png",
        ),
        "benchmark_dashboard": ScreenshotItem(
            "benchmark_dashboard",
            "性能测试后首页统计",
            "性能测试完成后，首页仪表盘同步刷新累计处理规模与异常统计。",
            SCREENSHOT_DIRS["benchmark"] / "04_dashboard_benchmark.png",
        ),
        "benchmark_stats": ScreenshotItem(
            "benchmark_stats",
            "性能测试后的日志统计",
            "性能测试日志截图用于说明系统保留了任务级执行记录。",
            SCREENSHOT_DIRS["benchmark"] / "05_stats_log_benchmark.png",
        ),
        "member_stage_panel": ScreenshotItem(
            "member_stage_panel",
            "个人发展阶段面板",
            "选中某位人员后点击查看发展阶段，系统以卡片流形式展示入党五阶段及各项条件的达成情况。",
            SCREENSHOT_DIRS["rich"] / "09_member_stage_panel.png",
        ),
        "validation_detail": ScreenshotItem(
            "validation_detail",
            "校验结果详情视图",
            "在校验结果页中选中某行后，右侧面板展示该人员的具体异常字段、异常原因和修改建议。",
            SCREENSHOT_DIRS["rich"] / "04_validation_detail_rich.png",
        ),
        "import_completed_real": ScreenshotItem(
            "import_completed_real",
            "真实数据导入完成界面",
            "使用真实规模数据导入后的结果展示，包含文件名、模板类型和记录条数。",
            SCREENSHOT_DIRS["rich"] / "03_import_completed_real.png",
        ),
        "rules_page_rich": ScreenshotItem(
            "rules_page_rich",
            "规则配置页面（数据填充态）",
            "处理任务后的规则配置页面，展示各类规则的编码、名称、级别和启用状态。",
            SCREENSHOT_DIRS["rich"] / "11_rules_config.png",
        ),
    }
    return {key: item for key, item in items.items() if item.path.exists()}


def add_title_page(doc: Document, title: str, subtitle: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(80)
    run = p.add_run(title)
    set_run_font(run, "微软雅黑", 22, bold=True, color=HEADER_COLOR)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(18)
    sub_run = p2.add_run(subtitle)
    set_run_font(sub_run, "宋体", 12, color=SUBTLE_COLOR)

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_before = Pt(200)
    info_run = p3.add_run(f"{SOFTWARE_NAME}\n版本号：{VERSION}\n生成日期：{datetime.now():%Y-%m-%d}")
    set_run_font(info_run, "宋体", 13)
    p3.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE

    doc.add_page_break()


def add_paragraph(doc: Document, text: str, *, indent: bool = True) -> None:
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.line_spacing = 1.75
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(text)
    set_run_font(run, "宋体", 12)


def add_bullet_paragraph(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(14)
    p.paragraph_format.line_spacing = 1.75
    run = p.add_run(f"· {text}")
    set_run_font(run, "宋体", 12)


def add_image_block(doc: Document, item: ScreenshotItem, width: float = 5.9,
                    fig_counter: dict | None = None, section_num: int | None = None) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    run = p.add_run()
    run.add_picture(str(item.path), width=Inches(width))

    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(6)
    if fig_counter is not None and section_num is not None:
        fig_counter.setdefault(section_num, 0)
        fig_counter[section_num] += 1
        caption = f"图{section_num}-{fig_counter[section_num]} {item.title}"
    else:
        caption = f"图：{item.title}"
    cap_run = cp.add_run(caption)
    set_run_font(cap_run, "宋体", 9, color=SUBTLE_COLOR)


def add_two_column_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for idx, header in enumerate(headers):
        hdr[idx].text = header
        for paragraph in hdr[idx].paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if paragraph.runs:
                set_run_font(paragraph.runs[0], "微软雅黑", 10, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = value
            for paragraph in cells[idx].paragraphs:
                paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                if paragraph.runs:
                    set_run_font(paragraph.runs[0], "宋体", 9)


def add_small_table(doc: Document, headers: list[str], rows: list[list[str]], title: str | None = None) -> None:
    if title:
        add_paragraph(doc, title, indent=False)
    add_two_column_table(doc, headers, rows)


def collect_code_files() -> list[Path]:
    include_suffixes = {".py", ".json", ".qss", ".spec"}
    skip_parts = {"__pycache__", "build", "dist", "data", "test_data", "_backup_20260408"}
    files: list[Path] = []
    for path in APP_DIR.rglob("*"):
        if not path.is_file():
            continue
        if any(part in skip_parts for part in path.parts):
            continue
        if path.name == "generate_softcopy_materials.py":
            continue
        if path.suffix.lower() in include_suffixes:
            files.append(path)
    files.sort()
    return files


def marker_for_file(path: Path, start: bool) -> str:
    rel = path.relative_to(APP_DIR).as_posix()
    label = "开始" if start else "结束"
    return f"# === 文件: {rel} {label} ==="


def wrap_code_line(line: str, width: int = 88) -> list[str]:
    expanded = line.replace("\t", "    ").rstrip()
    if not expanded:
        return []
    if len(expanded) <= width:
        return [expanded]
    chunks = textwrap.wrap(
        expanded,
        width=width,
        replace_whitespace=False,
        drop_whitespace=False,
        subsequent_indent="    ",
    )
    return chunks or [expanded]


def build_display_code_lines() -> list[str]:
    visual_lines: list[str] = []
    for path in collect_code_files():
        visual_lines.extend(wrap_code_line(marker_for_file(path, True)))
        raw_lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        for raw in raw_lines:
            if not raw.strip():
                continue
            visual_lines.extend(wrap_code_line(raw))
        visual_lines.extend(wrap_code_line(marker_for_file(path, False)))
    return visual_lines


def select_code_excerpt(lines: list[str], target: int = 2990) -> list[str]:
    if len(lines) <= target:
        return lines
    half = target // 2
    return lines[:half] + lines[-half:]


def write_code_text(lines: list[str]) -> None:
    resolve_writable_path(CODE_OUTPUT_TEXT).write_text(
        "\n".join(f"{idx:04d}: {line}" for idx, line in enumerate(lines, start=1)),
        encoding="utf-8",
    )


def generate_code_docx(lines: list[str]) -> None:
    doc = Document()
    section = doc.sections[0]
    configure_a4_section(section, portrait=True)
    section.top_margin = Inches(0.45)
    section.bottom_margin = Inches(0.35)
    section.left_margin = Inches(0.45)
    section.right_margin = Inches(0.45)

    table = doc.add_table(rows=len(lines), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    for idx, row in enumerate(table.rows, start=1):
        row.height = Inches(0.204)
        row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
        num_cell, code_cell = row.cells
        num_cell.width = Inches(0.6)
        code_cell.width = Inches(6.75)

        num_p = num_cell.paragraphs[0]
        num_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        num_p.paragraph_format.space_before = Pt(0)
        num_p.paragraph_format.space_after = Pt(0)
        num_p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        num_run = num_p.add_run(f"{idx:04d}")
        set_run_font(num_run, "Consolas", 6.3, color=SUBTLE_COLOR)

        code_p = code_cell.paragraphs[0]
        code_p.paragraph_format.space_before = Pt(0)
        code_p.paragraph_format.space_after = Pt(0)
        code_p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        code_run = code_p.add_run(lines[idx - 1])
        set_run_font(code_run, "Consolas", 6.3)

    if doc.paragraphs:
        tail = doc.paragraphs[-1]
        tail.paragraph_format.space_before = Pt(0)
        tail.paragraph_format.space_after = Pt(0)
        tail.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        if tail.runs:
            for run in tail.runs:
                set_run_font(run, "宋体", 1)
        else:
            run = tail.add_run("")
            set_run_font(run, "宋体", 1)

    doc.save(resolve_writable_path(CODE_OUTPUT_DOCX))


def generate_code_docx_numbered(lines: list[str]) -> None:
    """生成已编号版代码清单（单列表格，无行号）"""
    doc = Document()
    section = doc.sections[0]
    configure_a4_section(section, portrait=True)
    section.top_margin = Inches(0.45)
    section.bottom_margin = Inches(0.35)
    section.left_margin = Inches(0.45)
    section.right_margin = Inches(0.45)

    table = doc.add_table(rows=len(lines), cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    for idx, row in enumerate(table.rows, start=1):
        row.height = Inches(0.204)
        row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
        code_cell = row.cells[0]
        code_cell.width = Inches(7.35)

        code_p = code_cell.paragraphs[0]
        code_p.paragraph_format.space_before = Pt(0)
        code_p.paragraph_format.space_after = Pt(0)
        code_p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        code_run = code_p.add_run(lines[idx - 1])
        set_run_font(code_run, "Consolas", 6.3)

    if doc.paragraphs:
        tail = doc.paragraphs[-1]
        tail.paragraph_format.space_before = Pt(0)
        tail.paragraph_format.space_after = Pt(0)
        tail.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        if tail.runs:
            for run in tail.runs:
                set_run_font(run, "宋体", 1)
        else:
            run = tail.add_run("")
            set_run_font(run, "宋体", 1)

    doc.save(resolve_writable_path(CODE_OUTPUT_DOCX_N))


def run_git(repo: Path, args: list[str]) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
        check=False,
    )
    return (result.stdout or result.stderr).strip()


def format_terminal_block(title: str, body: str) -> str:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "Windows PowerShell",
        f"[{timestamp}] {title}",
        "",
        *body.splitlines(),
    ]
    return "\n".join(lines)


def get_file_timeline() -> list[tuple[str, str, str]]:
    records: list[tuple[str, str, str]] = []
    candidates: Iterable[Path] = (
        APP_DIR / "core",
        APP_DIR / "app",
        APP_DIR / "ui",
        APP_DIR / "infra",
    )
    files: list[Path] = []
    for folder in candidates:
        files.extend(path for path in folder.rglob("*") if path.is_file() and "__pycache__" not in path.parts)
    files.sort(key=lambda path: path.stat().st_mtime)
    for path in files[:20]:
        rel = path.relative_to(APP_DIR).as_posix()
        stage = rel.split("/", 1)[0]
        records.append((datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M"), stage, rel))
    return records


def render_terminal_image(text: str, output_path: Path, *, width: int = 1650) -> None:
    font_candidates = [
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/consola.ttf"),
    ]
    font_path = next((path for path in font_candidates if path.exists()), None)
    font = ImageFont.truetype(str(font_path), 24) if font_path else ImageFont.load_default()

    lines = text.splitlines() or [""]
    dummy = Image.new("RGB", (10, 10))
    measure = ImageDraw.Draw(dummy)
    line_height = measure.textbbox((0, 0), "Ag", font=font)[3] + 14
    padding = 36
    max_text_width = 0
    for line in lines:
        bbox = measure.textbbox((0, 0), line or " ", font=font)
        max_text_width = max(max_text_width, bbox[2] - bbox[0])
    canvas_width = max(width, max_text_width + padding * 2)
    canvas_height = padding * 2 + line_height * len(lines)

    image = Image.new("RGB", (canvas_width, canvas_height), color=(17, 24, 39))
    draw = ImageDraw.Draw(image)
    y = padding
    for idx, line in enumerate(lines):
        fill = (226, 232, 240)
        if idx == 0:
            fill = (134, 239, 172)
        elif idx == 1:
            fill = (147, 197, 253)
        draw.text((padding, y), line, fill=fill, font=font)
        y += line_height
    image.save(output_path)


def build_git_assets() -> dict[str, Path]:
    log_text = run_git(
        PROJECT_ROOT,
        ["log", "--graph", "--decorate", "--date=iso", "--pretty=format:%h %ad %d %s", "--stat", "-n", "12"],
    )
    reflog_text = run_git(
        PROJECT_ROOT,
        ["reflog", "--date=iso", "--pretty=%h %gd %ad %gs", "-n", "20"],
    )
    status_text = run_git(PROJECT_ROOT, ["status", "--short"])

    timeline_rows = get_file_timeline()
    timeline_text = "\n".join(f"{dt}  [{stage}]  {rel}" for dt, stage, rel in timeline_rows)

    assets = {
        "git_log": ASSET_DIR / "git_log_panel.png",
        "git_reflog": ASSET_DIR / "git_reflog_panel.png",
        "git_timeline": ASSET_DIR / "git_timeline_panel.png",
    }
    render_terminal_image(format_terminal_block("git log --graph --decorate --stat", log_text), assets["git_log"])
    combined_reflog = reflog_text + "\n\n" + "git status --short" + "\n" + (status_text or "(working tree clean)")
    render_terminal_image(format_terminal_block("git reflog + git status", combined_reflog), assets["git_reflog"])
    render_terminal_image(format_terminal_block("project timeline by file mtime", timeline_text), assets["git_timeline"])
    return assets


def generate_git_docx(git_assets: dict[str, Path]) -> None:
    doc = Document()
    set_document_defaults(doc)
    configure_a4_section(doc.sections[0], portrait=True)
    add_title_page(doc, "Git 开发过程记录", "基于仓库提交记录、工作区状态与文件时间线生成")

    commit_lines = run_git(
        PROJECT_ROOT,
        ["log", "--date=short", "--pretty=format:%h|%ad|%s", "-n", "20"],
    ).splitlines()
    reflog_lines = run_git(
        PROJECT_ROOT,
        ["reflog", "--date=short", "--pretty=%h|%ad|%gs", "-n", "20"],
    ).splitlines()

    doc.add_heading("1 编写目的", 1)
    add_paragraph(doc, "本材料用于说明 PartyFlow 发展党员备案表智能处理工具在研发阶段形成的版本迭代证据。材料以当前仓库的 Git 提交历史为主，结合工作区状态、文件时间线和测试截图，形成完整的辅助佐证链。")
    add_paragraph(doc, "由于该项目目前仍处于持续完善阶段，仓库中存在未提交的界面优化、截图脚本和测试数据整理工作，因此本说明同时记录了工作区状态与阶段性文件，以便对后续软著材料完善过程进行补充说明。")

    doc.add_heading("2 仓库概况", 1)
    add_paragraph(doc, "PartyFlow 仓库采用本地 Git 仓库进行管理，当前主分支为 main。仓库的核心代码分为 app、core、infra、ui 四层，能够对应导入、校验、导出、统计和界面展示等模块。")
    add_paragraph(doc, "从现有提交记录可以清晰看到项目从核心规则实现到图形界面完善的演进过程。虽然正式提交数较少，但提交内容覆盖了业务核心与界面层两个主要阶段，配合工作区中的后续优化产物，能够反映持续开发状态。")

    doc.add_heading("3 提交记录截图", 1)
    add_paragraph(doc, "下图为当前仓库导出的 git log 终端截图，包含提交哈希、提交时间、中文提交说明及文件统计信息。")
    add_image_block(doc, ScreenshotItem("git_log", "Git 日志终端截图", "", git_assets["git_log"]), width=6.2)

    doc.add_heading("4 Reflog 与工作区状态", 1)
    add_paragraph(doc, "考虑到软著审查越来越关注开发过程真实性，本材料额外保留 reflog 和工作区状态的终端取证。reflog 记录了 HEAD 的移动轨迹，能够说明仓库是在真实操作过程中逐步形成，而非一次性构造。")
    add_paragraph(doc, "工作区状态中出现的未提交文件主要是软著材料生成脚本、截图自动化脚本、性能验证截图和匿名化测试数据，这些内容与软件文档补充和演示材料整理直接相关。")
    add_image_block(doc, ScreenshotItem("git_reflog", "Reflog 与工作区状态截图", "", git_assets["git_reflog"]), width=6.2)

    doc.add_heading("5 文件时间线取证", 1)
    add_paragraph(doc, "除 Git 提交外，项目内大量源码文件保留了不同阶段的创建与修改时间。将关键文件按时间先后排序，可以看到项目先形成 core 层规则与工具模块，再逐步补充 infra 层、app 层和 ui 层，符合正常的软件开发节奏。")
    add_image_block(doc, ScreenshotItem("git_timeline", "关键源码文件时间线截图", "", git_assets["git_timeline"]), width=6.2)

    doc.add_heading("6 关键提交说明", 1)
    add_paragraph(doc, "下表按照时间顺序整理了当前仓库的主要提交说明，用于与上方截图互相印证。")
    add_two_column_table(
        doc,
        ["提交日期", "提交说明"],
        [[line.split("|", 2)[1], line.split("|", 2)[2]] for line in commit_lines if "|" in line],
    )

    doc.add_heading("7 Reflog 事件摘要", 1)
    add_paragraph(doc, "Reflog 事件能够反映当前仓库由初始化到后续两次功能提交的演进过程，与 Git log 展示的正式提交形成互补。")
    add_two_column_table(
        doc,
        ["日期", "事件说明"],
        [[line.split("|", 2)[1], line.split("|", 2)[2]] for line in reflog_lines if "|" in line],
    )

    doc.add_heading("8 工作区阶段性成果说明", 1)
    add_paragraph(doc, "当前工作区中较为集中的新增成果包括三类。第一类是软著材料配套脚本，例如截图生成脚本和文档生成脚本；第二类是真实性能测试产物，例如 benchmark 截图与测试结果文本；第三类是脱敏测试数据与导出结果，用于说明系统对真实业务表格的适配能力。")
    add_bullet_paragraph(doc, "界面截图覆盖了首页、导入、校验结果、问题清单、导出、统计日志等完整链路。")
    add_bullet_paragraph(doc, "性能截图展示了系统在大规模样本下的导入、校验和统计反馈结果。")
    add_bullet_paragraph(doc, "脱敏数据与导出目录能够佐证系统具备从原始表格到输出成果的完整业务闭环。")

    doc.add_heading("9 佐证材料使用建议", 1)
    add_paragraph(doc, "在正式提交软著材料时，建议将本文件作为辅助证明文档使用，可单独打印，也可以作为使用说明书的附录章节。若后续继续完善 Git 提交历史，可重新运行本脚本生成更新版截图和摘要表。")
    add_paragraph(doc, "需要特别说明的是，本材料只使用当前 PartyFlow 仓库及其实际文件时间线，不引用其他无关仓库的提交记录，避免出现证据链不一致的问题。")

    doc.save(resolve_writable_path(GIT_OUTPUT_DOCX))


def expand_rule_rows(rules: list[dict]) -> list[list[str]]:
    type_name = {
        "activist": "积极分子",
        "development": "发展对象",
        "probationary": "预备党员",
        "full_member": "转正预留",
    }
    severity_name = {"critical": "严重错误", "warning": "一般错误", "info": "风险提示"}
    return [
        [
            type_name.get(rule["table_type"], rule["table_type"]),
            rule["rule_name"],
            severity_name.get(rule["severity"], rule["severity"]),
            "启用" if rule["enabled"] else "停用",
        ]
        for rule in rules
    ]


def grouped_rule_rows(rules: list[dict]) -> dict[str, list[list[str]]]:
    groups = {
        "积极分子规则": [],
        "发展对象规则": [],
        "预备党员规则": [],
        "转正预留规则": [],
    }
    type_map = {
        "activist": "积极分子规则",
        "development": "发展对象规则",
        "probationary": "预备党员规则",
        "full_member": "转正预留规则",
    }
    for row, rule in zip(expand_rule_rows(rules), rules):
        groups[type_map.get(rule["table_type"], "积极分子规则")].append(row[1:])
    return {key: value for key, value in groups.items() if value}


def add_manual_steps(doc: Document, title: str, intro: str, steps: list[str], image: ScreenshotItem | None = None) -> None:
    doc.add_heading(title, 2)
    add_paragraph(doc, intro)
    for step in steps:
        add_bullet_paragraph(doc, step)
    if image:
        add_image_block(doc, image)


def generate_usage_docx() -> None:
    doc = Document()
    set_document_defaults(doc)
    configure_a4_section(doc.sections[0], portrait=True)
    doc.sections[0].top_margin = Inches(1.0)
    doc.sections[0].bottom_margin = Inches(0.9)
    doc.sections[0].left_margin = Inches(1.0)
    doc.sections[0].right_margin = Inches(1.0)
    add_title_page(doc, "使用说明书", "基于真实界面截图与业务流程编写")

    screenshots = get_screenshot_items()
    rules = load_rules()

    doc.add_heading("1 编写说明", 1)
    add_paragraph(doc, "本说明书面向高校基层党务工作者、学院组织员和数据复核人员，介绍 PartyFlow 发展党员备案表智能处理工具的安装、启动、数据导入、校验、导出和统计查询方法。文档按照真实操作顺序组织内容，尽量将用户在每个页面中看到的信息与下一步动作说明清楚。")
    add_paragraph(doc, "系统的目标不是替代 Excel 进行任意编辑，而是为发展党员备案表提供一套稳定的本地处理链路。软件将原始 Excel 表格视为输入源，通过模板识别、字段规范化、规则校验和分类导出，帮助使用者在短时间内发现逻辑问题并形成返修依据。")
    add_paragraph(doc, "当前版本重点支持积极分子备案表、发展对象备案表和预备党员备案表三类业务模板，软件运行于本地桌面环境，不依赖服务器和外网接口，适合在组织工作办公室、学院管理电脑等常规办公场景中使用。")

    doc.add_heading("2 软件概述", 1)
    add_paragraph(doc, "PartyFlow 采用 Python 与 PySide6 技术栈实现图形界面，核心架构分为四层。第一层为界面层，负责首页仪表盘、导入、校验结果、问题清单、规则配置、导出和统计页面；第二层为应用服务层，负责串联导入、校验、导出、统计等流程；第三层为业务核心层，负责模板识别、字段映射、日期规范化、身份证规则校验和问题构建；第四层为基础设施层，负责 Excel 读写、标记输出、SQLite 存储和日志落地。")
    add_paragraph(doc, "软件处理链路可以概括为“选择文件、自动识别、执行规范化、执行规则校验、查看结果、导出整改材料、回看统计日志”。其中自动识别与规范化是整个流程的前置步骤，能够最大程度接住基层填报表格中的脏数据，避免简单格式问题影响后续审查。")
    if "dashboard_initial" in screenshots:
        add_image_block(doc, screenshots["dashboard_initial"])

    doc.add_heading("3 运行环境与安装启动", 1)
    add_paragraph(doc, "软件建议运行在 Windows 桌面环境中，基础运行依赖包括 Python 3.11 及以上版本、PySide6、openpyxl 和 SQLite。若用户直接使用已打包的可执行文件，则无需单独安装 Python 环境。")
    add_paragraph(doc, "首次运行前，建议在本机创建固定的数据输入目录和结果输出目录，并确保待处理 Excel 文件未被其他程序占用。软件会在导入阶段自动备份源文件，因此输入目录应保留原始表格的只读副本，以便后续回溯。")
    add_paragraph(doc, "若通过源码方式运行，可在项目根目录执行依赖安装命令，再启动 main.py。若通过打包程序运行，双击执行文件后系统会自动创建 data 目录、日志目录和本地数据库文件。")
    add_bullet_paragraph(doc, "依赖安装：pip install -r requirements.txt")
    add_bullet_paragraph(doc, "源码启动：python main.py")
    add_bullet_paragraph(doc, "命令行校验：python cli.py validate <Excel路径> --export <导出目录>")
    if "dashboard_basic" in screenshots:
        add_image_block(doc, screenshots["dashboard_basic"])

    doc.add_heading("4 数据范围与模板准备", 1)
    add_paragraph(doc, "在正式导入前，使用人员需要确认待处理文件属于系统支持的三类模板之一。虽然软件具备模板识别和字段映射能力，但仍建议在班级或学院收表阶段尽量统一列名和标题格式，以提高自动识别的准确度。")
    add_paragraph(doc, "常见的可自动处理内容包括日期分隔符差异、字段别名、字符串前后空格、全角半角混用、身份证号中的大小写问题等。软件不要求使用者先手工逐列整理，而是鼓励先导入、后校验，由系统给出可视化问题列表。")
    add_paragraph(doc, "如果某些字段完全缺失，软件会在识别阶段提示关键信息不足；如果列名与标准模板不完全一致，系统会优先尝试使用别名映射进行纠正。")
    add_two_column_table(
        doc,
        ["支持模板", "处理重点"],
        [
            ["学生入党积极分子备案表", "年龄、谈话时限、公示与备案字段检查"],
            ["学生发展对象备案表", "培养满一年、票数逻辑、公示和政治审查相关字段"],
            ["学生预备党员备案表", "发展对象阶段时长、身份证逻辑、入党时间节点检查"],
        ],
    )
    if "import_empty" in screenshots:
        add_image_block(doc, screenshots["import_empty"])

    doc.add_heading("5 首页仪表盘使用说明", 1)
    add_paragraph(doc, "软件启动后默认进入首页仪表盘。该页面的主要作用是帮助使用人员快速判断最近一段时间内的软件使用状态，包括处理任务数量、累计处理记录数、异常数量和近期执行日志。")
    add_paragraph(doc, "首页的统计卡片并非静态装饰，而是与本地 SQLite 数据库中的历史记录同步。每次完成校验任务后，系统会将处理总数、异常数量、导出次数和处理耗时写入数据库，因此首页可以作为日常办公的工作看板。")
    add_paragraph(doc, "对于连续进行数据清洗和返修的场景，首页还能帮助使用者判断某一批表格是否已经完成复核，因为同一类表格多次导入后的累计记录会持续增长。")
    if "dashboard_after" in screenshots:
        add_image_block(doc, screenshots["dashboard_after"])

    add_manual_steps(
        doc,
        "5.1 首页常用操作",
        "在首页场景下，使用人员通常不会直接编辑数据，而是通过导航切换到对应功能页。首页更适合承担总览、确认和回看作用。",
        [
            "启动程序后等待首页卡片加载完成，确认统计区域已正常显示。",
            "查看“今日处理量”“累计处理量”“异常数量”等核心卡片，确认当前工作批次是否已入库。",
            "通过左侧或顶部导航切换到导入页，开始新的 Excel 处理任务。",
            "完成校验后返回首页，对比累计数量变化，确认本次任务已经写入日志数据库。",
        ],
        screenshots.get("dashboard_initial"),
    )

    doc.add_heading("6 文件导入与模板识别", 1)
    add_paragraph(doc, "导入页是整套流程的正式入口。进入导入页后，用户可以一次选择一个或多个 Excel 文件，系统会在接收路径后先执行原始文件备份，然后自动读取表头、子标题和记录行，并尝试识别模板类型。")
    add_paragraph(doc, "模板识别逻辑综合使用了标题文本、表头集合和字段别名映射。识别成功后，界面会展示文件名、识别出的表格类型、记录数量以及可能存在的字段缺失或字段别名调整情况。")
    add_paragraph(doc, "如果用户导入的是多个文件，系统会逐个处理并在列表中显示结果，因此适合在学院统一收表后批量完成初审。")
    add_paragraph(doc, "在备份逻辑方面，软件会将原始 Excel 自动复制到 data/backups 目录，并按时间戳重命名。这一设计便于后续追溯，也避免用户直接在源文件上覆盖操作。")
    if "import_complete" in screenshots:
        add_image_block(doc, screenshots["import_complete"])
    if "import_completed_real" in screenshots:
        add_paragraph(doc, "下图为使用真实规模数据完成导入后的界面截图，可以看到系统正确识别了模板类型和记录条数。")
        add_image_block(doc, screenshots["import_completed_real"])

    add_manual_steps(
        doc,
        "6.1 导入操作步骤",
        "以下步骤适用于单个文件和多个文件两种场景。",
        [
            "在导航栏切换到导入页面，点击文件选择控件。",
            "在系统文件对话框中选择一个或多个待处理 Excel 文件并确认。",
            "等待系统读取文件并自动识别模板类型，观察列表中的识别结果、记录数和提示信息。",
            "如果导入失败，先检查文件是否被占用、是否属于标准 Excel 文件、标题与表头是否完整。",
            "导入成功后，可继续执行校验流程，或返回列表继续补充其他文件。",
        ],
        screenshots.get("import_empty"),
    )

    doc.add_heading("7 字段规范化与数据清洗", 1)
    add_paragraph(doc, "导入完成后，系统不会直接对原始数据做业务规则判断，而是先进行规范化处理。规范化模块负责统一日期格式、清理多余空格、处理字段别名、清洗空字符串、标准化学号与身份证等文本内容。")
    add_paragraph(doc, "日期规范化是最关键的前置能力之一。系统能够处理“2023.10.24”“2023/10/24”“2023-10-24”以及包含多余空格的日期文本，并尽可能将其转换为标准日期对象，以便后续计算年龄、时间差和培养时长。")
    add_paragraph(doc, "在身份证校验场景中，系统会先判断长度和校验位，再尝试提取出生日期，与表中填写的出生日期进行对照。字段规范化越充分，后续规则校验得到的异常就越接近真正的业务问题，而不是格式性噪声。")
    add_paragraph(doc, "规范化后的数据不会覆盖原始导入文件，而是保存在内存结果中，并可在导出阶段生成一份单独的“规范化数据”结果表，用于与上报单位沟通。")
    add_two_column_table(
        doc,
        ["规范化对象", "处理方式"],
        [
            ["日期字段", "统一分隔符、去空格、尝试解析文本日期"],
            ["姓名/学院/班级", "去除前后空格、合并多余内部空格、统一别名"],
            ["学号/身份证号", "清洗非法字符、校验长度与格式"],
            ["票数字段", "转换为数值、识别异常字符、检查空值"],
            ["空字符串", "统一视为空值，避免误判为有效内容"],
        ],
    )

    doc.add_heading("8 规则校验与异常总览", 1)
    add_paragraph(doc, "完成规范化后，系统进入规则校验阶段。规则引擎会根据当前表格类型自动加载匹配的规则集合，并逐条对记录执行判断。校验结果包含严重错误、一般错误和风险提示三种层级，以帮助使用人员区分处理优先级。")
    add_paragraph(doc, "例如，在积极分子备案表中，系统会检查递交入党申请书时是否年满 18 周岁、是否在 1 个月内完成谈话、是否完成 7 天公示等；在发展对象备案表中，会重点检查培养时长和票数逻辑；在预备党员备案表中，则会同时关注发展对象阶段时长、身份证一致性和入党时间节点。")
    add_paragraph(doc, "校验结果页面不仅展示总体统计，还会在明细区域列出具体对象、异常字段、异常原因和建议处理方式。这样一来，使用者无需回到原始表格中盲目查找，而是可以根据结果页直接定位问题。")
    if "validation_result" in screenshots:
        add_image_block(doc, screenshots["validation_result"])
    if "validation_detail" in screenshots:
        add_paragraph(doc, "在校验结果页中选中某条记录后，右侧详情面板会展示该人员的具体异常字段、异常原因和修改建议，帮助复核人员快速了解问题上下文。")
        add_image_block(doc, screenshots["validation_detail"])

    doc.add_heading("8.1 个人发展阶段查看", 2)
    add_paragraph(doc, '校验结果页中提供了"查看发展阶段"功能按钮。选中某位人员后点击该按钮，系统会弹出个人发展阶段面板，以卡片流形式展示该人员在入党五个阶段中各项条件的达成情况。每个阶段包含若干条件卡片，绿色表示已达成、红色表示未达成、灰色表示无法判断。')
    add_paragraph(doc, "该功能适合用于快速了解某一人员的整体发展链路是否完整，特别是在排查时间节点和程序性条件时，卡片流视图比逐行文字阅读更加直观。")
    if "member_stage_panel" in screenshots:
        add_image_block(doc, screenshots["member_stage_panel"])

    doc.add_heading("9 问题清单页面与人工复核", 1)
    add_paragraph(doc, "问题清单页面适合在校验完成后的第二轮工作中使用。此时系统已经将异常压缩成一份待复核列表，使用人员可以围绕异常字段、姓名、班级、严重级别和规则依据展开人工复审。")
    add_paragraph(doc, "对于严重错误，通常需要退回上报单位重新核对原始材料；对于一般错误，可依据系统建议做格式修正；对于风险提示，则适合结合纸质档案或辅助证明材料再次确认。")
    add_paragraph(doc, "问题清单还能作为导出文档的来源之一，系统可将其输出为 Excel 文件，形成返修问题单。相比直接在总表上标注颜色，这种方式更便于跨班级或跨学院沟通。")
    if "issues_list" in screenshots:
        add_image_block(doc, screenshots["issues_list"])
    if "issues_basic" in screenshots:
        add_image_block(doc, screenshots["issues_basic"])

    doc.add_heading("10 规则配置与维护", 1)
    add_paragraph(doc, "规则配置页面用于集中展示规则编码、规则名称、适用表格、级别和启用状态。系统当前通过 rules.json 维护规则元数据，再由校验器实现对应判断逻辑。这种设计有利于后续根据组织工作制度变化进行扩展。")
    add_paragraph(doc, "在软件维护阶段，管理员可以通过规则页面了解当前启用规则的数量和分布，避免业务人员在不知道规则范围的情况下误解异常结果。对于未来扩展表格类型，如预备党员转正表，也可以沿用相同方式增加规则。")
    if "rules_page_rich" in screenshots:
        add_image_block(doc, screenshots["rules_page_rich"])
    elif "rules_page" in screenshots:
        add_image_block(doc, screenshots["rules_page"])
    for title, rows in grouped_rule_rows(rules).items():
        add_small_table(doc, ["规则名称", "级别", "状态"], rows, title=title)

    doc.add_heading("11 导出结果与拆分导出", 1)
    add_paragraph(doc, "当校验完成后，软件可一次性导出规范化数据、带标记的校验结果和问题清单。如果当前文件存在明显异常，建议先导出问题清单反馈上报单位；如果需要直接用于留档或分发，则可再执行拆分导出。")
    add_paragraph(doc, "拆分导出是 PartyFlow 的重要实用能力之一。系统支持按学院、班级和党支部三个维度输出目录树，每个目录下保留相应对象的子表文件。该功能在院系合并汇总后再次按班级下发时尤为高效。")
    add_paragraph(doc, "拆分输出目录会自动创建，文件名中保留原始表格类型和分组名称，便于接收人员识别。导出过程中不会覆盖原始输入文件。")
    if "export_page" in screenshots:
        add_image_block(doc, screenshots["export_page"])
    if "split_options" in screenshots:
        add_image_block(doc, screenshots["split_options"])
    if "export_basic" in screenshots:
        add_image_block(doc, screenshots["export_basic"])

    add_manual_steps(
        doc,
        "11.1 标准导出步骤",
        "执行标准导出前，建议先确认当前校验任务已经完成，结果页统计已稳定。",
        [
            "切换到导出页面，输入或选择导出目录。",
            "执行“导出全部结果”操作，生成规范化数据、校验结果和问题清单文件。",
            "打开导出目录，核对文件数量与命名是否正确。",
            "如需按组织结构分发，再选择拆分维度并执行拆分导出。",
            "导出完成后返回统计页或首页，确认本次任务已写入日志。",
        ],
        screenshots.get("export_page"),
    )

    doc.add_heading("12 统计日志与历史追踪", 1)
    add_paragraph(doc, "软件在每次校验任务结束后，会将文件名称、表格类型、处理记录数、异常数量、严重级别数量、导出次数和耗时写入本地数据库，并在统计日志页面展示。")
    add_paragraph(doc, "这一设计兼顾了两个实际场景。第一，办公人员需要回看某份表格是否已经处理过；第二，项目使用方希望评估软件在一个阶段内减少了多少人工审查压力。")
    add_paragraph(doc, "统计日志页面还可以作为培训材料使用。新接手的老师或学生助理可以通过历史记录了解软件在不同数据规模下的典型处理结果。")
    if "stats_log" in screenshots:
        add_image_block(doc, screenshots["stats_log"])
    if "stats_basic" in screenshots:
        add_image_block(doc, screenshots["stats_basic"])

    doc.add_heading("13 性能基准与大规模样本处理", 1)
    add_paragraph(doc, "为验证系统在真实工作场景中的可用性，项目准备了较大规模的脱敏样本和真实性能测试截图。基准测试主要观察三类指标：导入阶段的稳定性、校验阶段的耗时，以及统计页对大规模任务的反馈能力。")
    add_paragraph(doc, "从测试结果可以看出，系统能够处理千级以上记录的 Excel 表格，并保持界面结果的可读性。对于党务办公软件而言，这意味着系统不仅适用于单班级数据，也能胜任学院级或年级级汇总表的初审任务。")
    if "benchmark_import" in screenshots:
        add_image_block(doc, screenshots["benchmark_import"])
    if "benchmark_validation" in screenshots:
        add_image_block(doc, screenshots["benchmark_validation"])
    if "benchmark_dashboard" in screenshots:
        add_image_block(doc, screenshots["benchmark_dashboard"])
    if "benchmark_stats" in screenshots:
        add_image_block(doc, screenshots["benchmark_stats"])

    doc.add_heading("14 典型业务场景一：积极分子备案表", 1)
    add_paragraph(doc, "在积极分子备案表场景中，系统重点关注入党申请书时间、谈话完成时间、确定积极分子时间、公示情况和相关字段完整性。该类表格往往最先暴露出日期填写不规范和字段命名不统一的问题，因此导入后的规范化效果尤为明显。")
    add_paragraph(doc, "实际操作中，使用者可先导入学院汇总表，再根据结果页筛选出时间节点明显异常或年龄不符合要求的记录。对于需要反馈班级重新填写的情况，导出问题清单即可直接形成返修依据。")
    add_paragraph(doc, "如果上报单位提供的是多个班级文件，系统也支持连续导入并逐个校验，从而减少人工重复打开表格的操作。")
    add_bullet_paragraph(doc, "重点关注规则：年满 18 周岁、1 个月内完成谈话、2 个月后确定积极分子、7 天公示。")
    add_bullet_paragraph(doc, "推荐输出：问题清单 + 按班级拆分的返修文件。")

    doc.add_heading("15 典型业务场景二：发展对象备案表", 1)
    add_paragraph(doc, "在发展对象备案表场景中，规则校验的重点转向“培养教育考察满一年”“推荐票数逻辑一致”“赞成票超过半数”等程序性条件。相较于积极分子表，这一阶段对数值逻辑的依赖更强。")
    add_paragraph(doc, "使用人员在查看异常时，应特别关注投票相关字段是否存在空值、字符串数字或票数不守恒的情况。软件会将此类问题标记为严重错误，提醒使用者不要直接进入下一流程。")
    add_paragraph(doc, "对于已经明确无误的记录，可通过拆分导出形成院系或支部内部留档材料。")
    add_bullet_paragraph(doc, "重点关注规则：积极分子培养满一年、投票人数守恒、赞成票过半。")
    add_bullet_paragraph(doc, "推荐输出：规范化数据 + 校验结果文件。")

    doc.add_heading("16 典型业务场景三：预备党员备案表", 1)
    add_paragraph(doc, "在预备党员备案表场景中，系统同时校验发展对象阶段时长、入党时间节点和身份证信息一致性，因此属于三类模板中规则覆盖最密集的一类。")
    add_paragraph(doc, "当身份证号存在格式错误、校验位错误或与出生日期不一致时，系统会给出明确提示，帮助使用人员在正式报送前先完成证件信息核对。对于时间链条异常，如发展对象确定时间晚于入党时间等情况，系统也会在结果页直接呈现。")
    add_paragraph(doc, "如果该类表格数据量较大，建议先查看结果总览中的严重错误数量，再根据问题清单逐步复核。")
    add_bullet_paragraph(doc, "重点关注规则：发展对象到入党时间跨度、身份证格式、身份证与出生日期一致性。")
    add_bullet_paragraph(doc, "推荐输出：问题清单 + 标记结果表。")

    doc.add_heading("17 异常处理建议", 1)
    add_paragraph(doc, "软件输出的异常并不意味着所有记录都必须重新填写，而是提示使用人员根据严重程度采取不同策略。对于严重错误，建议先回到原始材料核实是否存在程序性违规；对于一般错误，可优先在上报模板中修正格式后重新导入；对于风险提示，应结合纸质材料或辅助说明判断是否接受。")
    add_paragraph(doc, "在实际办公中，最有效的工作方式通常不是立即人工逐条修改，而是先导出问题清单，按班级或学院汇总后统一反馈，再等待修改后的表格重新导入软件复核。这样可以保持数据处理链路的标准化。")
    add_bullet_paragraph(doc, "严重错误：优先复核原始材料与制度要求，不建议直接忽略。")
    add_bullet_paragraph(doc, "一般错误：可根据提示修正字段格式、补充缺失值后重新校验。")
    add_bullet_paragraph(doc, "风险提示：建议人工复核后再决定是否调整。")

    doc.add_heading("18 数据安全与本地存储", 1)
    add_paragraph(doc, "软件的全部处理过程均在本地桌面端完成，不依赖外部服务器或在线数据库。原始文件备份、日志、统计数据和临时结果均保存在本地目录中，便于符合校内办公环境的安全要求。")
    add_paragraph(doc, "项目还配套了脱敏数据脚本和匿名化测试样本，说明开发过程中已经考虑到使用真实党务数据时的隐私保护需求。正式使用时，仍建议将源文件目录、备份目录和导出目录区分设置，避免误删或混用。")
    add_bullet_paragraph(doc, "原始文件备份目录：data/backups")
    add_bullet_paragraph(doc, "日志目录：data/logs")
    add_bullet_paragraph(doc, "统计数据库：data/partycheck.db")

    doc.add_heading("19 常见问题与处理建议", 1)
    faqs = [
        "导入失败时，首先检查 Excel 文件是否仍被 WPS 或 Excel 占用。",
        "若模板识别失败，应确认标题文本、表头行和关键字段名称是否完整。",
        "当日期无法解析时，建议在原表中统一改为标准日期格式后再次导入。",
        "若身份证字段被识别为文本但内容异常，应检查是否混入空格、非法字符或长度不足。",
        "当问题清单为空但首页异常数量仍大于零时，应重新打开最近一次结果文件进行核对。",
        "拆分导出后若目录层级与预期不一致，通常是班级、学院或支部字段本身为空。",
        "统计页未刷新时，可重新进入首页或重新打开程序，让数据库统计重新加载。",
        "如果需要批量处理多个学院文件，建议先按学院建立输入目录，再一次性导入。",
        "对于制度变动产生的新规则，建议同步更新 rules.json 和对应校验器实现。",
        "如需做留档材料，可保留规范化数据、标记结果和问题清单三类文件。",
    ]
    for faq in faqs:
        add_bullet_paragraph(doc, faq)

    doc.add_heading("20 结语", 1)
    add_paragraph(doc, "PartyFlow 发展党员备案表智能处理工具将传统依赖人工核对和 Excel 临时公式的办公流程，升级为可复用的本地桌面软件流程。通过模板识别、规范化处理、规则校验、问题清单生成、拆分导出和统计日志记录，软件能够有效提升党员发展备案工作的准确率与处理效率。")
    add_paragraph(doc, "本说明书依据真实界面截图和实际功能编写，既可用于软著申报材料，也可作为后续培训和推广使用的用户手册。")

    doc.add_heading("21 界面元素详解", 1)
    interface_blocks = [
        ("21.1 首页仪表盘元素说明", screenshots.get("dashboard_initial"), [
            "首页上方的统计卡片用于汇总今日处理次数、累计处理量、异常数量和导出记录，适合在每次任务结束后快速确认本次处理是否已经落库。",
            "首页中部通常展示异常分布或最近处理摘要，这一部分的意义在于帮助使用者判断最近一批表格的质量情况，而不是重新编辑数据。",
            "首页下方的任务记录区域用于回看最近一次执行文件名称和处理结果，在学院统一收表场景下，能够帮助老师快速区分“已处理”和“待处理”文件。",
        ]),
        ("21.2 导入页面元素说明", screenshots.get("import_complete"), [
            "导入页最核心的控件是文件选择入口和结果列表。文件选择入口负责接收一个或多个 Excel 文件，结果列表则负责展示模板识别结果和记录数。",
            "导入结果中的文件名列有助于对照原始收表目录，模板类型列有助于判断系统是否正确识别，提示列则用于说明字段映射和识别异常信息。",
            "在需要批量导入多个学院文件时，建议先按照学院名称整理源文件目录，再集中导入，以便后续结合文件名快速定位异常来源。",
        ]),
        ("21.3 校验结果页面元素说明", screenshots.get("validation_detail") or screenshots.get("validation_result"), [
            "校验结果页顶部展示的是本次任务的总体统计，包括总人数、异常数、严重错误数、一般错误数和风险提示数。",
            "中间明细区用于按记录查看异常，通常包含姓名、字段名、异常说明和建议处理方式。该区域是人工复核最常使用的部分。",
            '选中某行后右侧面板展示详细异常信息，并可通过"查看发展阶段"按钮打开个人发展阶段面板，以卡片流形式展示入党五阶段及各项条件的达成情况。',
            "若系统发现的数据问题较多，建议先在顶部统计区确认严重错误占比，再决定是先导出问题清单还是继续人工逐条核对。",
        ]),
        ("21.3.1 个人发展阶段面板", screenshots.get("member_stage_panel"), [
            "个人发展阶段面板以卡片流形式展示入党五阶段（递交申请书、确定积极分子、确定发展对象、接收预备党员、预备党员转正）的进度和条件达成情况。",
            "每个阶段包含若干条件卡片，绿色边框表示该条件已达成，红色边框表示异常或未达成，灰色表示缺少数据无法判断。",
            "该面板便于复核人员从全局视角审视某位人员的发展链路是否完整，也可帮助定位哪个阶段出了问题。",
        ]),
        ("21.4 问题清单页面元素说明", screenshots.get("issues_list"), [
            "问题清单页适合用于二次审查和返修沟通。该页通常会将异常压缩为问题视图，使使用者能够聚焦于真正需要改动的记录。",
            "若学院数据量较大，建议结合问题清单和导出结果文件一起使用：问题清单用于反馈，标记结果文件用于留档或内部核验。",
            "在返修完成后重新导入时，使用者可直接对照上一轮问题清单查看是否已闭环，不需要重新在原始表格中盲查。",
        ]),
        ("21.5 导出页面元素说明", screenshots.get("export_page"), [
            "导出页通常包含输出目录选择区域、标准结果导出入口和拆分导出入口。其核心职责是将校验结果转化为可复用的办公文件。",
            "输出目录建议设置为独立文件夹，避免与原始收表目录混放。这样既方便统一打包，也能防止用户误把结果文件当作源文件再次导入。",
            "拆分维度选项决定了目录树的组织方式。不同学院的管理口径不同，使用人员可以依据组织结构选择按学院、班级或支部输出。",
        ]),
        ("21.6 统计日志页面元素说明", screenshots.get("stats_log"), [
            "统计日志页面用于查看历史处理记录，是软件区别于单次公式表的重要部分。它让软件从“处理一次就结束”变成“可积累的办公系统”。",
            "统计页不仅能看总量，还能看最近任务。对于需要做工作总结或阶段汇报的老师来说，这一页能够提供直接的数据支持。",
            "当多个助理轮流使用同一台办公电脑时，统计日志也能帮助追溯最近的执行任务，减少口头交接带来的遗漏。",
        ]),
    ]
    for heading, image, paragraphs in interface_blocks:
        doc.add_heading(heading, 2)
        for paragraph in paragraphs:
            add_paragraph(doc, paragraph)
        if image:
            add_image_block(doc, image)

    doc.add_heading("22 规则逐项解释", 1)
    add_paragraph(doc, "本章按照当前规则配置文件中的规则顺序，逐项说明规则的业务含义、系统触发条件和使用建议。这样做的目的是让使用人员不仅知道“哪里报错”，还知道“为什么报错”。")
    for index, rule in enumerate(rules, start=1):
        doc.add_heading(f"22.{index} {rule['rule_name']}", 2)
        add_paragraph(doc, f"规则编码为 {rule['rule_code']}，适用范围为 {rule['table_type']} 类型表格，当前在系统中处于{'启用' if rule['enabled'] else '停用'}状态，异常级别定义为 {rule['severity']}。")
        add_paragraph(doc, f"从业务含义看，{rule['description']}。当系统检测到该规则不满足时，会在结果页和问题清单中给出对应提示，提醒使用人员先核对原始表格，再结合制度要求判断是否需要退回整改。")

    doc.add_heading("23 结果文件与输出目录说明", 1)
    output_notes = [
        "规范化数据文件用于保留系统整理后的标准字段结果，适合在内部校对、二次分析或重新汇总时使用。",
        "校验结果文件会在表格中保留异常标记，适合用于留档，便于老师在 Excel 内直接看到重点问题位置。",
        "问题清单文件将异常摘要化为便于反馈的表结构，适合发给班级、学院或支部进行返修。",
        "拆分导出目录会根据所选维度生成层级文件夹，从而帮助使用者以更接近实际组织结构的方式分发数据。",
        "所有导出结果都建议按任务日期单独建目录保存，避免多次运行后文件彼此覆盖。",
    ]
    for note in output_notes:
        add_paragraph(doc, note)
    add_bullet_paragraph(doc, "标准导出适合形成完整留档材料。")
    add_bullet_paragraph(doc, "拆分导出适合形成下发或反馈材料。")
    add_bullet_paragraph(doc, "问题清单适合形成返修通知。")

    doc.add_heading("24 关键字段字典", 1)
    field_dictionary = {
        "积极分子备案表": [
            "姓名：用于结果定位和问题清单展示，是所有导出文件中的核心识别字段。",
            "出生年月日：配合身份证号一起核验年龄逻辑和出生日期一致性。",
            "入党申请书时间：用于判断是否年满 18 周岁，以及后续谈话时限是否满足要求。",
            "谈话时间：用于检查是否在规定时限内完成支部谈话。",
            "确定为入党积极分子时间：用于判断申请书到确定积极分子之间的间隔是否合理。",
            "公示起止时间：用于判断是否完成七天公示。",
            "学院：用于拆分导出与问题归属判断。",
            "班级：用于按班级返修和目录输出。",
            "所属支部：用于支部维度导出和问题归属。",
            "备注：用于保留人工补充说明。",
        ],
        "发展对象备案表": [
            "姓名：用于定位对象和拼接问题清单。",
            "入党申请书时间：用于回溯发展党员起点。",
            "确定为入党积极分子时间：用于计算培养期时长。",
            "确定为发展对象时间：用于判断是否满一年培养教育和考察。",
            "投票人数：与赞成票、反对票、弃权票共同参与票数逻辑校验。",
            "赞成票：用于判断是否达到过半要求。",
            "反对票：用于检查总票数守恒。",
            "弃权票：用于检查总票数守恒。",
            "学院与班级：用于拆分目录和返修通知对象识别。",
            "政治审查/培训相关字段：用于辅助判断程序条件是否齐备。",
        ],
        "预备党员备案表": [
            "姓名：用于主键式定位。",
            "身份证号：用于校验位检查和出生日期反向提取。",
            "出生年月日：用于与身份证号比对。",
            "入党申请书时间：作为完整发展链条的起点。",
            "确定为入党积极分子时间：用于判断前段培养时长。",
            "确定为发展对象时间：用于判断发展对象阶段是否满足要求。",
            "入党时间：用于判断支部大会通过和接收预备党员的关键节点。",
            "学院、班级、支部：用于目录化导出和归属管理。",
            "票数字段：用于辅助校验支部大会表决逻辑。",
            "备注：用于记录特殊情况说明。",
        ],
    }
    for index, (title, entries) in enumerate(field_dictionary.items(), start=1):
        doc.add_heading(f"24.{index} {title}", 2)
        for entry in entries:
            add_bullet_paragraph(doc, entry)

    doc.add_heading("25 三类业务完整操作案例", 1)
    case_steps = {
        "积极分子表完整案例": [
            "准备一份积极分子备案表原始 Excel，并确认文件未被其他程序占用。",
            "进入导入页，选择该文件并观察模板识别结果。",
            "确认系统识别为积极分子备案表，检查记录数是否正确。",
            "运行校验并进入结果页，先查看总体异常数量。",
            "逐条查看年龄、谈话时限和公示相关提示。",
            "将问题清单导出给上报单位或班级负责人。",
            "如需分班返修，执行按班级拆分导出。",
            "返修后再次导入同名文件，验证异常是否减少。",
            "完成后返回首页和统计页，确认本次任务已写入历史日志。",
        ],
        "发展对象表完整案例": [
            "准备发展对象备案表，重点关注票数字段是否完整。",
            "导入后确认模板识别和记录数正确。",
            "运行校验，先查看严重错误数量，重点关注培养期和投票逻辑。",
            "打开问题清单页，定位赞成票、反对票和弃权票不守恒的记录。",
            "将问题清单导出，交由对应单位复核原始会议材料。",
            "必要时导出规范化数据，辅助内部再次汇总。",
            "通过拆分导出功能按学院或支部形成内部留档文件。",
            "返修后二次导入，观察严重错误是否全部清除。",
            "回看统计页，确认同一批次文件的前后处理差异。",
        ],
        "预备党员表完整案例": [
            "准备预备党员备案表，重点核对身份证号与出生日期字段是否存在。",
            "进入导入页选择文件，等待系统完成模板识别。",
            "运行校验后，在结果页重点查看身份证与日期相关异常。",
            "对比问题清单中的身份证格式提示与出生日期不一致提示。",
            "将问题清单和标记结果文件同时导出，用于返修与留档。",
            "如需按支部分发，选择党支部作为拆分维度生成子表。",
            "返修后重新导入并执行第二轮校验。",
            "确认严重错误显著减少后，保留最终结果文件用于后续报送。",
            "在统计页回看该批次处理记录，形成阶段性工作痕迹。",
        ],
    }
    case_images = [screenshots.get("import_complete"), screenshots.get("validation_result"), screenshots.get("export_page")]
    for idx, (title, steps) in enumerate(case_steps.items(), start=1):
        doc.add_heading(f"25.{idx} {title}", 2)
        add_paragraph(doc, f"{title} 用于说明软件在真实办公链路中的连续使用方式。以下步骤并非演示性质，而是可以直接套用到日常工作中的处理顺序。")
        for step in steps:
            add_bullet_paragraph(doc, step)
        image = case_images[idx - 1] if idx - 1 < len(case_images) else None
        if image:
            add_image_block(doc, image)

    doc.add_heading("26 返修闭环与协同流程建议", 1)
    collaboration_notes = [
        "在学院统一收表后，建议先由管理老师或助理使用软件完成第一轮校验，不要立即手工修改总表。",
        "第一轮校验结束后，应导出问题清单，并按学院、班级或支部汇总问题类型。",
        "问题清单应连同必要的原始字段说明一起反馈给上报单位，避免仅给出“有错”而不说明依据。",
        "上报单位完成修改后，建议仍使用原始文件命名规则回传，以便在第二轮导入中快速比对。",
        "第二轮导入的目的不是再次人工通读，而是验证上一轮问题是否真正闭环。",
        "若某些记录持续报错，可将其标记为需要纸质材料复核的对象，避免在线上表格中无限往返。",
        "返修流程完成后，应将最终规范化数据、校验结果文件和问题清单一起归档，形成完整工作痕迹。",
        "如需阶段汇报，可通过统计页与日志页整理本轮处理量、异常数和返修轮次。",
    ]
    for note in collaboration_notes:
        add_paragraph(doc, note)

    doc.add_heading("27 运维、打包与二次扩展说明", 1)
    maintenance_notes = [
        "项目提供了 build.py，用于将当前桌面程序打包为可执行文件，便于在没有 Python 环境的办公电脑上部署。",
        "若后续需要新增模板类型，可沿用当前四层架构，在 core 层增加识别和校验逻辑，在 app 层补充流程编排，在 ui 层增加结果展示。",
        "规则配置采用 JSON 管理，适合在制度变化后进行增量维护；但涉及真正判断逻辑时，仍需同步更新校验器实现。",
        "统计数据库采用 SQLite，本地可备份、可迁移，适合轻量办公系统的部署方式。",
        "界面截图和性能测试脚本说明，项目已经为后续培训、验收和软著申报预留了材料生成能力。",
        "若需做第二、第三份软著，建议以数据脱敏测试工具和拆分导出归档工具为独立边界进行再包装，而不是简单改名复制。",
        "后续若增加网络同步或多人协作能力，应明确区分本地桌面版与服务化版本，以保持产品边界清晰。",
        "每次完成重要功能升级后，建议同步补充 Git 提交、截图和使用说明更新，避免后续材料追补过于被动。",
    ]
    for note in maintenance_notes:
        add_paragraph(doc, note)

    doc.add_heading("28 页面提示语与处理动作对照", 1)
    prompt_map = [
        ("文件已被其他程序占用", "通常出现在 Excel 或 WPS 未关闭时。建议先关闭原文件，再重新导入。"),
        ("文件编码异常", "说明导入对象可能不是标准 Excel 文件，或文件本身已损坏。建议先另存为新的 xlsx 后再尝试。"),
        ("模板识别失败", "说明标题或表头信息不足以判断类型。应先核对模板名称、关键列名和表头完整性。"),
        ("缺少关键字段", "表明某些必须字段在当前文件中不存在。应先在源表中补齐字段，再重新导入。"),
        ("日期格式无法解析", "常见于混用文本日期、空格、点号或缺少年份的写法。应统一为标准日期后再试。"),
        ("身份证号未填写", "属于直接影响后续核验的基础信息缺失，建议优先整改。"),
        ("身份证号格式错误", "通常与位数不足、包含非法字符或校验位不正确有关。"),
        ("身份证号与出生日期不一致", "说明证件信息和表中手填出生日期存在冲突，需要回看原始材料。"),
        ("申请书后 1 个月内应完成谈话", "属于时间节点提醒，需对照制度要求和原始记录复核。"),
        ("培养须满 1 年以上", "主要用于发展对象和预备党员链路的时长判断。若不满足，通常不能直接进入下一环节。"),
        ("推荐票数逻辑校验失败", "说明投票人数与赞成、反对、弃权之和不一致，应优先检查会议记录。"),
        ("赞成票应超过半数", "属于程序性规则，若不满足通常不能判定通过。"),
    ]
    for index, (title, action) in enumerate(prompt_map, start=1):
        doc.add_heading(f"28.{index} {title}", 2)
        add_paragraph(doc, f"该提示语反映的是系统在自动识别、规范化或规则判断阶段发现的典型问题。出现“{title}”时，使用人员不应急于在结果页直接解释，而应先确认错误是否来自源表填写问题。")
        add_paragraph(doc, action)

    doc.add_heading("29 规范化前后示例说明", 1)
    normalization_examples = [
        ("日期分隔符统一", "原始值可能为 2025.03.08、2025/03/08 或 2025 - 03 - 08，规范化后统一参与日期计算。"),
        ("姓名空格清理", "对前后空格和多余内部空格进行收束，避免同一人因空格差异被误判为不同记录。"),
        ("学院名称别名统一", "将常见别名、简称或冗余空格统一为标准学院名称，方便拆分导出。"),
        ("班级字段整理", "对班级中的多余空格、全角字符和异常后缀进行整理，减少按班级拆分时的目录分裂。"),
        ("身份证号字符净化", "清理空格和非法字符，必要时统一字母大小写，保证后续校验位计算能够成功。"),
        ("数值字段文本转数值", "将文本数字转为可计算数值，确保投票逻辑和人数统计正确执行。"),
        ("空字符串转空值", "避免把空字符串误当作合法内容，从而影响缺失值判断。"),
        ("字段别名映射", "例如把“身份证号码”“出生日期”“党支部名称”等别名映射为系统标准字段。"),
        ("标题文本修整", "模板识别阶段会利用标题关键词和表头组合共同判断表格类型。"),
        ("备注字段保留", "系统不会随意清洗备注中的有效说明，而是优先保留人工录入的上下文。"),
    ]
    for index, (title, body) in enumerate(normalization_examples, start=1):
        doc.add_heading(f"29.{index} {title}", 2)
        add_paragraph(doc, f"{title} 是规范化模块中的典型处理动作。其目的并不是改变业务事实，而是把表格中的表述方式统一到系统可计算、可比对、可导出的标准状态。")
        add_paragraph(doc, body)
    if "rules_page" in screenshots:
        add_image_block(doc, screenshots["rules_page"])

    doc.add_heading("30 分角色使用建议", 1)
    role_guides = {
        "学院组织员": [
            "适合负责第一轮批量导入、总体结果把关和返修节奏控制。",
            "建议优先关注严重错误数量和问题清单导出，而不是逐行人工修改总表。",
            "适合利用统计页形成阶段性工作量汇总。",
        ],
        "党支部书记或支委老师": [
            "适合使用拆分导出结果和问题清单，围绕支部内个别对象进行复核。",
            "在票数逻辑和程序性条件相关问题上，应结合会议记录与纸质材料再次确认。",
            "对于风险提示类问题，应保留书面说明，避免只做口头判断。",
        ],
        "学生助理或数据录入人员": [
            "适合负责源表预检查、返修回收和二次导入验证。",
            "建议严格区分源文件目录和结果文件目录，避免误导入已经标记过的结果表。",
            "对无法理解的严重错误，应及时升级给老师处理，而不是自行推断修改。",
        ],
    }
    for index, (role, notes) in enumerate(role_guides.items(), start=1):
        doc.add_heading(f"30.{index} {role}", 2)
        for note in notes:
            add_paragraph(doc, note)

    doc.add_heading("31 归档、命名与留痕建议", 1)
    archive_notes = [
        "建议以“年份-批次-表格类型”为一级目录，以“原始文件、规范化结果、问题清单、拆分文件、截图取证”为二级目录存储。",
        "标准导出结果建议保留日期后缀，便于多轮返修时区分不同版本。",
        "若同一份表格经过两轮以上返修，应保留每轮问题清单，以说明问题闭环过程。",
        "若软件用于学院级长期工作，建议每学期单独备份一次 SQLite 数据库和日志目录。",
        "对外反馈时建议发送问题清单和必要的标记结果，不建议直接发送数据库文件。",
        "若需提交软著或验收材料，建议同时保留使用说明、代码清单、Git 记录、截图和测试结果文本。",
        "对涉敏数据文件，应先执行脱敏或仅在校内安全环境中流转，避免通过开放社交工具传输原始表格。",
        "如需长期归档，建议对导出目录进行压缩包留存，并附上处理日期和责任人说明。",
    ]
    for note in archive_notes:
        add_paragraph(doc, note)
    if "export_basic" in screenshots:
        add_image_block(doc, screenshots["export_basic"])

    doc.add_heading("32 培训与推广使用建议", 1)
    training_steps = [
        "首次培训应先讲清软件定位，即它是校验和归档工具，而不是任意编辑器。",
        "培训时建议以三类真实业务场景分别演示一次完整流程，确保参训人员知道不同模板的关注重点。",
        "应重点说明问题清单的使用方式，让使用者明白系统输出的真正价值在于返修闭环。",
        "培训材料中应保留首页、导入页、结果页、问题清单页和导出页截图，方便后续复训。",
        "若办公人员流动较大，建议将本说明书打印或另存为 PDF，作为常备操作手册。",
        "在推广阶段可先从某一类表格开始试点，待团队熟悉后再覆盖全部三类模板。",
        "每次制度更新后，应安排一次小规模复训，说明新增规则和字段变化。",
        "若软件未来扩展到转正表或纪实表，建议继续沿用当前“导入-校验-导出-统计”的培训逻辑。",
    ]
    for step in training_steps:
        add_paragraph(doc, step)

    doc.add_heading("33 操作核对清单", 1)
    checklists = [
        "核对待导入文件是否为标准 Excel 文件。",
        "核对文件是否仍被其他程序占用。",
        "核对标题与表头是否完整。",
        "核对源文件目录和输出目录是否区分清楚。",
        "核对导入后模板识别结果是否正确。",
        "核对记录数是否与原表一致。",
        "核对校验结果页顶部统计是否已生成。",
        "核对问题清单是否成功导出。",
        "核对拆分导出目录层级是否符合预期。",
        "核对统计页是否已写入本次任务。",
        "核对返修后二次导入的异常数量是否下降。",
        "核对最终留档文件是否包含规范化结果、标记结果和问题清单。",
    ]
    for item in checklists:
        add_bullet_paragraph(doc, item)

    doc.add_heading("34 按页面操作脚本示例", 1)
    scripted_flows = {
        "首页脚本": [
            "打开程序后等待首页完成加载。",
            "确认统计卡片是否显示今日处理量与累计处理量。",
            "查看最近任务记录是否存在上一轮处理痕迹。",
            "确认导航栏可正常切换到导入页。",
            "若首页为空白，先检查数据库或日志目录是否正常生成。",
            "准备开始新任务时，先记录本轮待处理文件数量。",
            "完成处理后再次回到首页，对比累计数量是否变化。",
            "如需形成阶段性汇报，可截图首页统计结果。",
        ],
        "导入页脚本": [
            "进入导入页后先确认文件选择控件状态正常。",
            "点击文件选择入口，选取一个或多个 Excel 文件。",
            "观察导入列表中每个文件的识别结果。",
            "确认文件名、模板类型和记录数是否与预期一致。",
            "如识别失败，立即查看提示信息，不进入后续校验。",
            "如识别成功，继续执行校验流程。",
            "若需要补充其他文件，可继续添加，不必重新启动程序。",
            "导入结束后应确认原始文件备份已经生成。",
        ],
        "校验页脚本": [
            "运行校验后先查看顶部汇总统计。",
            "重点确认严重错误数量是否大于零。",
            "再查看一般错误和风险提示的分布情况。",
            "切换明细区域，按字段查看异常原因。",
            "对重要对象进行人工备注或记录。",
            "必要时先导出问题清单，再继续逐条复核。",
            "若结果明显异常，应回看模板识别和规范化过程。",
            "校验页确认完毕后进入问题清单页或导出页。",
        ],
        "问题清单页脚本": [
            "进入问题清单页后先确认异常总数与结果页一致。",
            "按严重程度优先处理严重错误。",
            "再按班级、学院或支部梳理问题归属。",
            "将姓名、字段名和异常原因整理为反馈清单。",
            "如需二次复核，可与原始表格对照检查。",
            "确认问题清单可用于生成返修通知。",
            "返修完成后，将旧问题清单与新结果进行比对。",
            "必要时保留每轮问题清单用于工作留痕。",
        ],
        "导出页脚本": [
            "进入导出页后先选择独立输出目录。",
            "执行标准导出，生成规范化数据、校验结果和问题清单。",
            "打开导出目录确认三类文件是否全部存在。",
            "根据实际需求选择拆分维度。",
            "执行拆分导出并检查目录层级是否正确。",
            "如需反馈班级，优先使用拆分文件与问题清单。",
            "如需留档，保留标准导出文件和拆分目录。",
            "导出完成后记录本轮输出目录位置。",
        ],
        "统计页脚本": [
            "进入统计页后查看最新任务是否已写入。",
            "确认处理量、异常数和导出数是否同步变化。",
            "对照首页数据，确认统计口径一致。",
            "如有多次返修，可通过时间顺序查看前后变化。",
            "必要时截图统计页，用于阶段汇报。",
            "当统计页长时间无更新时，应检查数据库写入是否正常。",
            "对长期项目建议定期备份统计数据库。",
            "统计页适合在工作总结阶段统一查看，而不是替代结果页复核。",
        ],
    }
    for index, (title, steps) in enumerate(scripted_flows.items(), start=1):
        doc.add_heading(f"34.{index} {title}", 2)
        add_paragraph(doc, f"{title} 用于培训新用户时逐步演示页面操作。按照下列顺序执行，能够让使用人员在最短时间内掌握页面职责与关键动作。")
        for step in steps:
            add_bullet_paragraph(doc, step)

    doc.add_heading("35 复核模板与判断口径建议", 1)
    review_templates = [
        "先看模板识别是否正确，再看结果；不要在模板识别错误的前提下直接解读异常。",
        "先看严重错误，再看一般错误，最后看风险提示；不要三类问题混在一起处理。",
        "先核对基础身份字段，再核对时间字段，最后核对票数字段和备注字段。",
        "对时间链条问题，应以原始制度和纸质材料为准，不要只看单个字段。",
        "对票数问题，应同时核对总人数、到会人数和有表决权人数，避免只修一个数字。",
        "对身份证问题，应同时核对证件号码、出生日期和表格录入来源。",
        "对公示和备案问题，应核对是否属于字段漏填，还是程序本身未执行。",
        "对返修结果，应重点关注上一轮问题是否真正消失，而不是只看异常总数是否下降。",
        "对多轮返修仍未解决的问题，应标记为人工重点复核对象。",
        "对已确认合理但仍存在风险提示的记录，可在备注或附件中保留人工说明。",
    ]
    for item in review_templates:
        add_paragraph(doc, item)

    doc.add_heading("36 边界场景与特殊情况说明", 1)
    edge_cases = [
        "若同一名学生在不同表格中出现名称书写差异，应先确认是否为同一人，再决定是否统一名称。",
        "若班级字段为空但学院字段完整，可先按学院导出，再要求班级补录。",
        "若某些历史表格缺少标准化标题，建议在保留原数据的前提下补充必要标题后再导入。",
        "若原始表格存在合并单元格或特殊备注行，应在导入前先确认系统读取范围是否正确。",
        "若同一批次文件来自多个学院，建议分学院导入并分别留档，避免问题清单过度混杂。",
        "若制度要求发生调整，应在新旧规则切换期间保留版本说明，避免同一批数据使用不同口径。",
        "若返修周期较长，建议保留每次导出的结果文件和问题清单，形成完整证据链。",
        "若需将结果发给不熟悉系统的人员，建议附带本说明书相关章节截图，而不是只发送问题清单。",
        "若发现模板外的自定义字段，建议暂时保留，不要直接删除，以防丢失业务说明。",
        "若界面截图用于培训或申报材料，应优先使用脱敏数据或测试数据，避免暴露真实身份信息。",
    ]
    for item in edge_cases:
        add_paragraph(doc, item)

    doc.add_heading("37 学院级批量处理标准作业流程", 1)
    batch_sop = [
        "第一步，建立本轮处理目录，将原始表格、结果文件和拆分目录分开存放。",
        "第二步，按学院或批次汇总待处理表格，确认文件命名规则统一。",
        "第三步，启动软件并进入导入页，一次性导入当前批次文件。",
        "第四步，先查看模板识别结果，确保没有混入不支持的文件。",
        "第五步，对识别成功的文件逐个执行校验，并记录严重错误数量。",
        "第六步，先导出问题清单，再决定是否同步导出标记结果文件。",
        "第七步，根据管理口径选择按学院、班级或支部执行拆分导出。",
        "第八步，将问题清单和必要的结果文件反馈给对应单位。",
        "第九步，回收返修后的文件，再次导入系统进行复核。",
        "第十步，对比前后两轮异常数量，确认是否闭环。",
        "第十一步，保留最终规范化数据、校验结果、问题清单和拆分目录。",
        "第十二步，在统计页确认本轮处理记录已经写入本地数据库。",
    ]
    for item in batch_sop:
        add_paragraph(doc, item)

    doc.add_heading("38 培训问答与答疑口径", 1)
    qas = [
        "问：为什么导入前还要统一模板？答：因为模板越统一，系统自动识别越稳定，返修成本越低。",
        "问：软件能不能直接修改源表？答：软件的重点是校验和导出，不建议直接把它当作编辑器使用。",
        "问：问题清单里的风险提示是否一定要修改？答：不一定，但需要人工复核并保留处理依据。",
        "问：为什么同一字段在不同表格里规则不同？答：因为不同阶段的业务要求和校验口径不同。",
        "问：拆分导出后为什么有“未知班级”目录？答：通常是原表中的班级字段为空或格式异常。",
        "问：为什么首页统计和问题清单数量不完全相同？答：首页看的是任务级汇总，问题清单看的是异常明细。",
        "问：软件是否可以处理历史年份表格？答：可以，但仍需确认标题和关键字段满足识别条件。",
        "问：为什么同一人会报多个问题？答：因为系统按字段和规则逐条判断，一条记录可能同时触发多个异常。",
        "问：是否可以只导出问题清单而不导出结果表？答：可以，但留档时建议三类文件一起保留。",
        "问：规则变化后旧数据怎么办？答：建议区分规则版本，并保留口径说明。",
        "问：如果多位老师共用一套材料怎么办？答：建议统一目录结构，并定期备份数据库和日志。",
        "问：为什么有些页面截图和我电脑显示略有差异？答：界面尺寸和字体会影响细节，但功能流程一致。",
        "问：是否必须每次都拆分导出？答：不是，只有需要下发到班级、学院或支部时才建议拆分。",
        "问：返修后还要重新导入吗？答：需要，只有重新校验才能确认问题真正闭环。",
        "问：统计页的意义是什么？答：它能保留长期使用痕迹，方便总结处理量和问题分布。",
    ]
    for item in qas:
        add_paragraph(doc, item)

    doc.add_heading("39 字段填报与复核补充清单", 1)
    detailed_checks = [
        "复核姓名是否与纸质材料一致。",
        "复核性别、民族等基础信息是否完整。",
        "复核出生日期是否与身份证号一致。",
        "复核身份证号是否为 18 位且无空格。",
        "复核学院名称是否采用统一口径。",
        "复核专业名称是否存在简称和全称混用。",
        "复核班级名称是否包含多余空格或异常符号。",
        "复核所属支部名称是否完整。",
        "复核入党申请书时间是否可解析。",
        "复核谈话时间是否可解析且顺序正确。",
        "复核确定积极分子时间是否晚于申请书时间。",
        "复核确定发展对象时间是否满足培养期要求。",
        "复核入党时间是否满足前置阶段要求。",
        "复核公示时间是否填写完整。",
        "复核备案时间是否与制度要求相符。",
        "复核投票人数是否为整数。",
        "复核赞成票、反对票、弃权票之和是否守恒。",
        "复核赞成票是否超过半数。",
        "复核备注中是否说明了特殊情况。",
        "复核导出目录命名是否清晰。",
        "复核问题清单是否覆盖所有严重错误。",
        "复核返修后是否再次导入验证。",
        "复核留档材料是否包括规范化结果和问题清单。",
        "复核日志与统计是否已经写入本地数据库。",
    ]
    for item in detailed_checks:
        add_bullet_paragraph(doc, item)

    doc.add_heading("40 规则核对问句模板", 1)
    rule_questions = [
        "该对象递交入党申请书时是否已经年满 18 周岁？",
        "申请书提交后是否在规定期限内完成了谈话？",
        "确定积极分子时间是否晚于申请书时间且满足最小间隔？",
        "确定发展对象前是否已经完成一年以上培养教育和考察？",
        "票数字段是否全部填写、是否都为合法整数？",
        "赞成票是否确实超过了投票人数或有表决权人数的一半？",
        "公示是否真实执行且时间长度达到制度要求？",
        "备案是否在规定节点完成并有相应记录？",
        "身份证号是否存在录入错误、缺位、空格或校验位异常？",
        "身份证提取出的出生日期是否与表中日期一致？",
        "所属学院、班级、支部字段是否足以支持后续拆分导出？",
        "备注中是否对特殊情况给出了足够的人工说明？",
    ]
    for item in rule_questions:
        add_paragraph(doc, item)

    doc.add_heading("41 导出成果应用场景清单", 1)
    export_uses = [
        "用于向班级反馈本轮返修问题。",
        "用于向学院汇报本批次表格质量情况。",
        "用于支部内部复核个别对象的程序性问题。",
        "用于整理阶段性工作总结中的处理量与异常量。",
        "用于保存规范化后的可再次汇总数据。",
        "用于形成年级、学院或支部维度的拆分档案。",
        "用于留存问题闭环过程中的每轮返修依据。",
        "用于培训新接手工作人员了解常见错误分布。",
        "用于后续扩展更多模板类型时的对照样本。",
        "用于项目验收、软著申报和成果展示中的佐证材料。",
        "用于脱敏后构建测试样本和性能测试案例。",
        "用于对照统计页验证本次任务是否已经真正完成。",
    ]
    for item in export_uses:
        add_paragraph(doc, item)

    doc.add_heading("42 后续扩展规划说明", 1)
    expansion_plan = [
        "可以在现有模板识别能力基础上扩展预备党员转正表。",
        "可以引入更多字段字典，用于覆盖学院自定义模板别名。",
        "可以增加更细粒度的时间规则，覆盖季度思想汇报和半年考察场景。",
        "可以扩展导出目录结构，以适配院系、年级和支部混合口径。",
        "可以把统计页的数据进一步做成图表化趋势分析。",
        "可以将规则配置页进一步增强为可视化启停界面。",
        "可以把脱敏工具、测试样本生成和主系统分离成独立软件成果。",
        "可以对接更多校内办公流程，但应保持桌面端本地处理的安全边界。",
        "可以保留现有四层架构，为后续切换前端技术提供条件。",
        "可以继续补足 Git 记录、截图和材料脚本，形成更完整的开发档案。",
        "可以根据老师反馈继续压缩或拉伸某些章节的体量，使说明书更贴合申报要求。",
        "可以在后续版本中补充针对不同角色的快捷操作入口和模板向导。",
    ]
    for item in expansion_plan:
        add_paragraph(doc, item)

    doc.add_heading("43 数据治理补充建议", 1)
    governance_notes = [
        "建议在收表阶段就明确统一的文件命名规则。",
        "建议对历史表格先做模板盘点，再决定是否批量导入。",
        "建议对字段别名较多的学院先建立本地映射清单。",
        "建议对每轮返修保留版本号和日期标记。",
        "建议对特殊情况建立人工备注口径，避免多人解释不一致。",
        "建议把问题清单作为正式反馈文档，而不是口头转述。",
        "建议在阶段结束后统一压缩归档结果文件。",
        "建议定期抽样检查统计页与实际文件数量是否一致。",
        "建议对性能测试样本单独保存，便于后续重复验证。",
        "建议对规则变更记录形成内部说明文档。",
    ]
    for item in governance_notes:
        add_paragraph(doc, item)

    doc.add_heading("44 培训课堂演示建议", 1)
    demo_notes = [
        "先演示首页与导入页，让新用户理解软件入口。",
        "再演示一次标准导入和模板识别结果。",
        "随后演示规则校验结果页，说明三类异常级别。",
        "再演示问题清单页，说明为什么它适合反馈整改。",
        "之后演示标准导出与拆分导出，形成完整闭环。",
        "最后演示统计页，说明软件如何保留长期工作痕迹。",
        "培训结束前应安排一次返修后二次导入示例。",
        "若课堂时间有限，应优先讲清问题清单与拆分导出的价值。",
        "若参训人员角色不同，应分别说明老师和助理的操作重点。",
        "演示时应尽量使用脱敏样本，避免真实数据外泄。",
    ]
    for item in demo_notes:
        add_paragraph(doc, item)

    doc.save(resolve_writable_path(MANUAL_OUTPUT_DOCX))


def write_index(selected_code_lines: int) -> None:
    content = f"""# PartyFlow 软著材料说明

本目录由 `partycheck/generate_softcopy_materials.py` 自动生成，主要产物如下：

- `PartyFlow-源代码清单.docx`：全局连续编号的代码文档，当前正文共 `{selected_code_lines}` 行。
- `PartyFlow-源代码清单.txt`：与代码文档对应的纯文本版本，便于抽查和二次编辑。
- `PartyFlow-使用说明.docx`：基于真实截图与操作流程扩写的图文版使用说明。
- `PartyFlow-Git开发过程记录.docx`：基于当前仓库 Git 提交、reflog 和文件时间线生成的开发过程佐证。
- `assets/`：生成 Git 终端截图时使用的图片资源。

说明：

- 本次生成只使用 `PartyFlow` 项目本身的源码、截图和 Git 信息，不引用其他无关仓库的提交记录。
- 使用说明按 Word 标准标题样式组织，便于左侧导航显示。
- 代码文档采用全局连续序号，且移除了源码空行。
"""
    resolve_writable_path(INDEX_OUTPUT).write_text(content, encoding="utf-8")


def postprocess_usage_numbered(src_path: Path, dst_path: Path) -> None:
    """Post-process usage docx: replace '图：XXX' captions with '图N-M XXX' numbered format."""
    import re
    doc = Document(str(src_path))
    current_section = 0
    fig_counter: dict[int, int] = {}

    for p in doc.paragraphs:
        txt = p.text.strip()
        # Track current Heading 1 section number
        if p.style.name == "Heading 1":
            m = re.match(r"(\d+)\s", txt)
            if m:
                current_section = int(m.group(1))
        # Replace caption format
        if txt.startswith("\u56fe\uff1a") and len(txt) < 80 and current_section > 0:
            title = txt[2:]  # Remove "图："
            fig_counter.setdefault(current_section, 0)
            fig_counter[current_section] += 1
            new_caption = f"\u56fe{current_section}-{fig_counter[current_section]} {title}"
            for run in p.runs:
                run.text = ""
            if p.runs:
                p.runs[0].text = new_caption
            else:
                r = p.add_run(new_caption)
                set_run_font(r, "\u5b8b\u4f53", 9, color=SUBTLE_COLOR)

    doc.save(str(resolve_writable_path(dst_path)))


def write_code_text_numbered(lines: list[str]) -> None:
    """Write code text without line numbers for the numbered edition."""
    resolve_writable_path(CODE_OUTPUT_TEXT_N).write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


def main() -> None:
    ensure_dirs()
    display_code_lines = build_display_code_lines()
    selected_code_lines = select_code_excerpt(display_code_lines, target=2990)

    # Original format
    write_code_text(selected_code_lines)
    generate_code_docx(selected_code_lines)

    git_assets = build_git_assets()
    generate_usage_docx()
    generate_git_docx(git_assets)
    write_index(len(selected_code_lines))

    # Numbered format (软著材料/最终结果-已编号)
    generate_code_docx_numbered(selected_code_lines)
    write_code_text_numbered(selected_code_lines)
    postprocess_usage_numbered(MANUAL_OUTPUT_DOCX, MANUAL_OUTPUT_DOCX_N)

    import shutil
    shutil.copy2(str(GIT_OUTPUT_DOCX), str(resolve_writable_path(GIT_OUTPUT_DOCX_N)))
    if INDEX_OUTPUT.exists():
        shutil.copy2(str(INDEX_OUTPUT), str(resolve_writable_path(INDEX_OUTPUT_N)))

    print(f"Generated files in: {OUTPUT_DIR}")
    print(f"Numbered edition in: {OUTPUT_DIR_NUMBERED}")


if __name__ == "__main__":
    main()
