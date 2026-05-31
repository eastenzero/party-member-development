from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image, ImageDraw, ImageFont


SOFTWARE_NAME = "学生入党积极分子档案管理系统"
SOFTWARE_SHORT_NAME = "入党积极分子档案管理系统"
VERSION = "V1.0"
COMPLETION_DATE = "2026年03月20日"

REPO_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = REPO_ROOT.parents[1]
OUTPUT_DIR = REPO_ROOT / "docs" / "softcopy"
ASSET_DIR = OUTPUT_DIR / "assets"

EXPLANATION_TEMPLATE = WORKSPACE_ROOT / "说明文档模板（最新版）.docx"
CODE_TEMPLATE = WORKSPACE_ROOT / "代码文档模板（最新版）.docx"

SOURCE_EXTENSIONS = {".ts", ".tsx", ".prisma", ".css", ".html"}
CODE_EXCLUDED_FILES = {
    "packages/web/src/styles/global.css",
    "packages/web/src/pages/PlaceholderPage.tsx",
    "packages/web/src/components/AppHeader.tsx",
    "packages/server/src/routes/generator.routes.ts",
    "packages/web/src/components/TestDataModal.tsx",
}
CODE_TOTAL_LINES = 3000


@dataclass
class ManualShot:
    filename: str
    title: str
    entry: str
    steps: list[str]
    result: str


@dataclass
class TestStep:
    index: int
    action: str
    result: str
    screenshot: Path


MANUAL_SHOTS = [
    ManualShot(
        "00-overview.png",
        "综合首页",
        "系统启动后默认进入综合首页，无需登录。",
        [
            "启动前后端服务，浏览器访问系统地址。",
            "系统默认进入综合首页，顶部显示平台总人数、本月新增、审批中、已通过、异常数据等统计卡片。",
            "点击阶段卡片中的“查看看板”或“进入列表”按钮，可继续进入对应业务阶段。",
        ],
        "界面会展示三个业务阶段的概览入口，便于用户从平台视角快速进入具体模块。",
    ),
    ManualShot(
        "10-activist-dashboard.png",
        "积极分子阶段统计看板",
        "在左侧菜单选择积极分子管理，点击“看板分析”进入。",
        [
            "进入积极分子阶段后，点击侧边栏的看板菜单。",
            "系统请求统计接口并加载人数、通过率、平均成绩、审批数据等指标。",
            "向下滚动页面可查看学历、年级、性别、民族和月度趋势图表。",
        ],
        "界面会展示积极分子阶段的核心统计图表，用于辅助管理人员掌握阶段数据分布和趋势。",
    ),
    ManualShot(
        "11-activist-list.png",
        "积极分子阶段列表页",
        "在积极分子管理模块点击“档案列表”进入。",
        [
            "进入列表页后，在顶部筛选区域输入姓名、性别、年级、专业、学历层次等条件。",
            "点击查询按钮后，系统刷新当前列表结果。",
            "可继续执行新增、编辑、删除、批量删除、导入、导出等操作。",
        ],
        "界面会显示符合条件的档案数据表格，支持分页浏览和多种维护操作。",
    ),
    ManualShot(
        "13-activist-form.png",
        "积极分子阶段表单页",
        "在积极分子列表页点击“新增”或“编辑”按钮进入。",
        [
            "点击新增后，系统打开档案表单界面。",
            "依次填写姓名、性别、出生日期、民族、籍贯、专业、年级、班级、学历层次等字段。",
            "点击保存后，系统执行前后端校验，并自动计算年龄、申请时间等业务指标。",
        ],
        "界面会显示完整的档案录入表单，保存成功后返回列表页或继续进入审批流程。",
    ),
    ManualShot(
        "12-activist-approval.png",
        "积极分子阶段审批页",
        "在积极分子管理模块点击“审批管理”进入。",
        [
            "进入审批页后，系统展示待审批档案和审批统计信息。",
            "选中某条记录后，可查看其审批状态和历史记录。",
            "点击通过、退回等操作按钮后，系统更新审批状态并写入审批记录。",
        ],
        "界面会展示审批结果和记录信息，便于追踪档案在审批流程中的流转情况。",
    ),
    ManualShot(
        "14-activist-test-data-modal.png",
        "积极分子测试数据弹窗",
        "在积极分子列表页点击“生成测试数据”按钮进入。",
        [
            "打开弹窗后，输入需要生成的测试数据数量。",
            "点击确认后，系统批量生成模拟档案。",
            "返回列表页后，可看到新增的测试数据并继续执行删除清理操作。",
        ],
        "界面会弹出测试数据生成对话框，适用于演示、联调和功能验证场景。",
    ),
    ManualShot(
        "20-development-dashboard.png",
        "发展对象阶段统计看板",
        "在左侧菜单切换到发展对象管理后，点击“看板分析”进入。",
        [
            "点击阶段切换菜单后，系统切换到发展对象业务上下文。",
            "进入看板后，系统重新加载该阶段的人数、审批和图表数据。",
        ],
        "界面会展示与发展对象阶段对应的统计指标，说明系统支持多阶段统一分析。",
    ),
    ManualShot(
        "21-development-list.png",
        "发展对象阶段列表页",
        "在发展对象管理模块点击“档案列表”进入。",
        [
            "在列表页继续使用条件筛选、分页浏览和导出功能。",
            "点击任一记录的编辑按钮，可进入发展对象阶段的档案编辑界面。",
        ],
        "界面与积极分子阶段保持一致，但数据范围已切换为发展对象阶段。",
    ),
    ManualShot(
        "23-development-form.png",
        "发展对象阶段表单页",
        "在发展对象列表页点击“新增”或“编辑”进入。",
        [
            "系统打开表单页面并保留当前阶段信息。",
            "输入或修改相关字段后点击保存，系统自动校验输入内容。",
        ],
        "界面会显示与当前阶段对应的档案录入界面，保证多阶段录入体验一致。",
    ),
    ManualShot(
        "22-development-approval.png",
        "发展对象阶段审批页",
        "在发展对象管理模块点击“审批管理”进入。",
        [
            "系统加载发展对象阶段的待审批数据。",
            "管理人员可查看审批记录，并执行通过或退回操作。",
        ],
        "界面会展示发展对象阶段的审批状态、统计和操作按钮。",
    ),
    ManualShot(
        "24-development-test-data-modal.png",
        "发展对象测试数据弹窗",
        "在发展对象列表页点击“生成测试数据”按钮进入。",
        [
            "输入数量并点击确认。",
            "系统生成发展对象阶段的模拟档案数据。",
        ],
        "界面会弹出测试数据生成框，生成后返回列表即可看到新增记录。",
    ),
    ManualShot(
        "30-probationary-dashboard.png",
        "预备党员阶段统计看板",
        "在左侧菜单切换到预备党员管理后，点击“看板分析”进入。",
        [
            "系统切换业务阶段后重新请求统计接口。",
            "页面展示该阶段的总人数、通过率、审批情况及图表分析结果。",
        ],
        "界面会展示预备党员阶段的多维统计结果，体现系统的阶段化管理能力。",
    ),
    ManualShot(
        "31-probationary-list.png",
        "预备党员阶段列表页",
        "在预备党员管理模块点击“档案列表”进入。",
        [
            "利用顶部筛选区域查询目标档案。",
            "通过表格按钮执行查看、编辑、删除、导出等常用操作。",
        ],
        "界面会显示预备党员阶段的数据列表，并保留与其他阶段一致的交互方式。",
    ),
    ManualShot(
        "33-probationary-form.png",
        "预备党员阶段表单页",
        "在预备党员列表页点击“新增”或“编辑”进入。",
        [
            "进入表单后填写或修改档案字段。",
            "点击保存后，系统完成校验并写入数据库。",
        ],
        "界面会显示预备党员阶段的档案录入表单，保证数据录入流程统一。",
    ),
    ManualShot(
        "32-probationary-approval.png",
        "预备党员阶段审批页",
        "在预备党员管理模块点击“审批管理”进入。",
        [
            "系统加载预备党员阶段的审批数据和统计结果。",
            "点击审批操作后，系统更新状态并追加审批记录。",
        ],
        "界面会展示预备党员阶段的审批流转情况，用于完成阶段审核工作。",
    ),
    ManualShot(
        "34-probationary-test-data-modal.png",
        "预备党员测试数据弹窗",
        "在预备党员列表页点击“生成测试数据”按钮进入。",
        [
            "在弹窗内输入数量后点击确认。",
            "系统生成预备党员阶段测试档案并刷新列表。",
        ],
        "界面会弹出测试数据生成框，便于快速准备演示或测试数据。",
    ),
]


def sort_key(path: Path) -> tuple[int, str]:
    rel = path.as_posix()
    if rel.startswith("packages/shared"):
        return (0, rel)
    if rel.startswith("packages/server/prisma"):
        return (1, rel)
    if rel.startswith("packages/server/src"):
        return (2, rel)
    if rel.startswith("packages/web/src"):
        return (3, rel)
    if rel.startswith("packages/web"):
        return (4, rel)
    return (5, rel)


def list_source_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in {".git", "node_modules", "dist", "docs"} for part in path.parts):
            continue
        if path.suffix.lower() not in SOURCE_EXTENSIONS:
            continue
        files.append(path)
    return sorted(files, key=lambda item: sort_key(item.relative_to(root)))


def compute_repo_stats(root: Path) -> dict[str, int]:
    file_count = 0
    total_lines = 0
    nonblank_lines = 0
    for path in list_source_files(root):
        file_count += 1
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        total_lines += len(lines)
        nonblank_lines += sum(1 for line in lines if line.strip())
    return {
        "file_count": file_count,
        "total_lines": total_lines,
        "nonblank_lines": nonblank_lines,
    }


def get_git_history(root: Path) -> dict[str, object]:
    log_lines = subprocess.check_output(
        ["git", "-C", str(root), "log", "--reverse", "--date=iso", "--pretty=format:%ad|%h|%an|%s"],
        text=True,
        encoding="utf-8",
    ).splitlines()
    graph = subprocess.check_output(
        ["git", "-C", str(root), "log", "--oneline", "--graph", "--decorate", "--all", "-n", "12"],
        text=True,
        encoding="utf-8",
    ).rstrip()
    latest_hash = log_lines[-1].split("|", 3)[1]
    show = subprocess.check_output(
        ["git", "-C", str(root), "show", "--stat", "--oneline", latest_hash],
        text=True,
        encoding="utf-8",
    ).rstrip()
    return {
        "lines": log_lines,
        "count": len(log_lines),
        "first": log_lines[0] if log_lines else "",
        "last": log_lines[-1] if log_lines else "",
        "graph": graph,
        "show": show,
    }


def find_full_test_dir(root: Path) -> Path | None:
    candidates: list[Path] = []
    for base in [root, root.parent, root.parent.parent]:
        if not base.exists():
            continue
        for path in base.glob("full-test-*"):
            if path.is_dir():
                candidates.append(path)
    if not candidates:
        return None
    candidates.sort(key=lambda item: item.stat().st_mtime, reverse=True)
    return candidates[0]


def parse_step_log(full_test_dir: Path | None) -> tuple[list[TestStep], dict[str, str]]:
    if full_test_dir is None:
        return [], {}

    step_log = full_test_dir / "step-log.md"
    if not step_log.exists():
        return [], {}

    metadata: dict[str, str] = {}
    steps: list[TestStep] = []
    for line in step_log.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if stripped.startswith("- 测试时间:"):
            metadata["test_time"] = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("- 测试地址:"):
            metadata["test_url"] = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("|") and "screenshots/" in stripped and "步骤" not in stripped and "---" not in stripped:
            parts = [part.strip() for part in stripped.strip("|").split("|")]
            if len(parts) < 4:
                continue
            try:
                index = int(parts[0])
            except ValueError:
                continue
            action = parts[1]
            result = parts[2]
            screenshot_rel = parts[3]
            screenshot = full_test_dir / screenshot_rel
            steps.append(TestStep(index=index, action=action, result=result, screenshot=screenshot))
    return steps, metadata


def make_document(template_path: Path | None = None) -> Document:
    return Document(str(template_path)) if template_path and template_path.exists() else Document()


def save_document(document: Document, target_path: Path) -> Path:
    try:
        document.save(target_path)
        return target_path
    except PermissionError:
        fallback = target_path.with_name(f"{target_path.stem}-更新版{target_path.suffix}")
        document.save(fallback)
        return fallback


def disable_word_line_numbers(document: Document) -> None:
    for section in document.sections:
        sect_pr = section._sectPr
        for child in list(sect_pr):
            if child.tag == qn("w:lnNumType"):
                sect_pr.remove(child)


def clear_document_body(document: Document) -> None:
    body = document._element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)


def set_header_text(document: Document, text: str) -> None:
    for section in document.sections:
        header = section.header
        if not header.paragraphs:
            header.add_paragraph()
        paragraph = header.paragraphs[0]
        paragraph.clear()
        run = paragraph.add_run(text)
        set_run_font(run, "宋体", 10)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT


def set_page_margins(document: Document, top_cm: float, bottom_cm: float, left_cm: float, right_cm: float) -> None:
    for section in document.sections:
        section.top_margin = Cm(top_cm)
        section.bottom_margin = Cm(bottom_cm)
        section.left_margin = Cm(left_cm)
        section.right_margin = Cm(right_cm)


def set_run_font(run, east_asia_font: str, size_pt: float, latin_font: str | None = None) -> None:
    run.font.size = Pt(size_pt)
    run.font.name = latin_font or east_asia_font
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    r_fonts.set(qn("w:eastAsia"), east_asia_font)
    r_fonts.set(qn("w:ascii"), latin_font or east_asia_font)
    r_fonts.set(qn("w:hAnsi"), latin_font or east_asia_font)


def configure_normal_style(document: Document, font_name: str = "宋体", font_size: float = 10, line_spacing: float = 15) -> None:
    normal = document.styles["Normal"]
    normal.font.name = font_name
    normal.font.size = Pt(font_size)
    r_pr = normal._element.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    r_fonts.set(qn("w:eastAsia"), font_name)
    r_fonts.set(qn("w:ascii"), "Times New Roman")
    r_fonts.set(qn("w:hAnsi"), "Times New Roman")
    fmt = normal.paragraph_format
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    fmt.line_spacing = Pt(line_spacing)

    if "CodeLine" not in document.styles:
        style = document.styles.add_style("CodeLine", WD_STYLE_TYPE.PARAGRAPH)
    else:
        style = document.styles["CodeLine"]
    style.font.name = "Consolas"
    style.font.size = Pt(10)
    style_r_pr = style._element.get_or_add_rPr()
    style_fonts = style_r_pr.rFonts
    if style_fonts is None:
        style_fonts = OxmlElement("w:rFonts")
        style_r_pr.append(style_fonts)
    style_fonts.set(qn("w:eastAsia"), "等线")
    style_fonts.set(qn("w:ascii"), "Consolas")
    style_fonts.set(qn("w:hAnsi"), "Consolas")
    style_fmt = style.paragraph_format
    style_fmt.space_before = Pt(0)
    style_fmt.space_after = Pt(0)
    style_fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    style_fmt.line_spacing = Pt(15)

    heading_specs = {
        "Heading 1": ("黑体", 16),
        "Heading 2": ("黑体", 14),
        "Heading 3": ("黑体", 12),
    }
    for style_name, (ea_font, size) in heading_specs.items():
        if style_name not in document.styles:
            continue
        heading_style = document.styles[style_name]
        heading_style.font.name = ea_font
        heading_style.font.size = Pt(size)
        h_r_pr = heading_style._element.get_or_add_rPr()
        h_fonts = h_r_pr.rFonts
        if h_fonts is None:
            h_fonts = OxmlElement("w:rFonts")
            h_r_pr.append(h_fonts)
        h_fonts.set(qn("w:eastAsia"), ea_font)
        h_fonts.set(qn("w:ascii"), "Times New Roman")
        h_fonts.set(qn("w:hAnsi"), "Times New Roman")
        heading_style.paragraph_format.space_before = Pt(6)
        heading_style.paragraph_format.space_after = Pt(6)


def add_heading(document: Document, text: str, level: int = 1) -> None:
    style_name = f"Heading {level}" if f"Heading {level}" in document.styles else None
    paragraph = document.add_paragraph(style=style_name)
    run = paragraph.add_run(text)
    set_run_font(run, "黑体", 16 if level == 1 else 14)
    run.bold = True
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(6)


def add_paragraph(document: Document, text: str, indent: bool = False) -> None:
    paragraph = document.add_paragraph()
    if indent:
        paragraph.paragraph_format.first_line_indent = Cm(0.74)
    run = paragraph.add_run(text)
    set_run_font(run, "宋体", 10.5)
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    paragraph.paragraph_format.line_spacing = Pt(20)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)


def add_bullet(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    run = paragraph.add_run(f"• {text}")
    set_run_font(run, "宋体", 10.5)
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    paragraph.paragraph_format.line_spacing = Pt(20)


def add_table(document: Document, rows: list[tuple[str, str]], headers: tuple[str, str]) -> None:
    table = document.add_table(rows=1, cols=2)
    try:
        table.style = "Table Grid"
    except KeyError:
        pass
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.rows[0].cells[0].text = headers[0]
    table.rows[0].cells[1].text = headers[1]
    for left, right in rows:
        cells = table.add_row().cells
        cells[0].text = left
        cells[1].text = right
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    set_run_font(run, "宋体", 10.5)


def add_image_with_caption(document: Document, path: Path, caption: str, description: str) -> None:
    img_para = document.add_paragraph()
    img_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img_para.paragraph_format.space_before = Pt(6)
    img_para.paragraph_format.space_after = Pt(6)
    img_para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    run = img_para.add_run()
    run.add_picture(str(path), width=Cm(15.6))

    cap_para = document.add_paragraph()
    cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_para.paragraph_format.space_before = Pt(0)
    cap_para.paragraph_format.space_after = Pt(0)
    cap_para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    run = cap_para.add_run(caption)
    set_run_font(run, "宋体", 10.5)
    run.bold = True

    add_paragraph(document, description, indent=True)


def build_code_lines(root: Path) -> list[str]:
    selected: list[Path] = []
    for path in list_source_files(root):
        rel = path.relative_to(root).as_posix()
        if rel in CODE_EXCLUDED_FILES:
            continue
        selected.append(path)

    raw_lines: list[str] = []
    for path in selected:
        rel = path.relative_to(root).as_posix()
        file_lines = [line.rstrip() for line in path.read_text(encoding="utf-8", errors="ignore").splitlines() if line.strip()]
        raw_lines.append(f"// ===== 文件：{rel} 开始 =====")
        raw_lines.extend(file_lines)
        raw_lines.append(f"// ===== 文件：{rel} 结束 =====")

    if len(raw_lines) != CODE_TOTAL_LINES:
        raise RuntimeError(f"代码行数应为 {CODE_TOTAL_LINES}，当前为 {len(raw_lines)}")

    return [f"{index:04d}: {text}" for index, text in enumerate(raw_lines, start=1)]


def generate_code_doc(root: Path, stats: dict[str, int]) -> tuple[Path, Path]:
    lines = build_code_lines(root)
    txt_path = OUTPUT_DIR / f"{SOFTWARE_NAME}-代码.txt"
    docx_path = OUTPUT_DIR / f"{SOFTWARE_NAME}-代码.docx"
    txt_path.write_text("\n".join(lines), encoding="utf-8")

    document = make_document(CODE_TEMPLATE)
    clear_document_body(document)
    set_page_margins(document, 2, 1, 2, 2)
    set_header_text(document, f"{SOFTWARE_NAME}{VERSION}")
    configure_normal_style(document, "宋体", 10, 15)
    disable_word_line_numbers(document)

    for line in lines:
        paragraph = document.add_paragraph(style="CodeLine")
        run = paragraph.add_run(line)
        set_run_font(run, "等线", 10, "Consolas")
        paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        paragraph.paragraph_format.line_spacing = Pt(15)
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)

    saved_path = save_document(document, docx_path)
    return txt_path, saved_path


def build_manual_intro(document: Document, metadata: dict[str, str]) -> None:
    add_heading(document, "第一章 系统描述")
    add_heading(document, "1.1 系统价值", level=2)
    add_paragraph(document, "本系统面向高校党组织学生党员发展档案管理场景，围绕入党积极分子、发展对象、预备党员三个阶段提供统一的数据录入、审批流转、统计分析和导入导出能力。系统能够减少手工登记和纸质传递带来的错误，提高档案管理规范化、数字化和可追踪性。", indent=True)
    add_heading(document, "1.2 系统功能描述", level=2)
    add_bullet(document, "综合首页：集中展示平台总体数据，并提供阶段入口。")
    add_bullet(document, "统计看板：展示人数、通过率、平均成绩以及多维图表。")
    add_bullet(document, "档案列表：支持条件查询、分页浏览、批量删除、导入和导出。")
    add_bullet(document, "档案表单：支持新增、编辑、校验和业务指标自动计算。")
    add_bullet(document, "审批管理：支持提交审批、审批通过、退回和记录追踪。")
    add_bullet(document, "测试数据：支持批量生成模拟档案数据，便于演示和联调。")

    add_heading(document, "第二章 系统模块介绍")
    add_paragraph(document, "本手册根据完整功能测试流程编写，按照“点击什么、出现什么界面、接下来可以做什么”的方式依次说明各功能模块。若无特殊说明，系统启动后直接进入综合首页，无需登录。", indent=True)
    if metadata.get("test_time"):
        add_paragraph(document, f"本次说明文档参考的完整测试时间为：{metadata['test_time']}。", indent=True)
    if metadata.get("test_url"):
        add_paragraph(document, f"本次说明文档参考的测试地址为：{metadata['test_url']}。", indent=True)


def format_step_result(result: str) -> str:
    if result == "成功":
        return "该步骤执行成功，系统界面如图所示。"
    return f"该步骤在测试中记录结果为：{result}。"


def generate_manual_doc(root: Path, full_test_dir: Path | None) -> Path:
    docx_path = OUTPUT_DIR / f"{SOFTWARE_NAME}-使用说明.docx"
    document = make_document(EXPLANATION_TEMPLATE)
    clear_document_body(document)
    set_header_text(document, f"{SOFTWARE_NAME}{VERSION}")
    configure_normal_style(document, "宋体", 10.5, 20)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(SOFTWARE_NAME)
    set_run_font(run, "黑体", 18)
    run.bold = True

    steps, metadata = parse_step_log(full_test_dir)
    build_manual_intro(document, metadata)

    if steps:
        section_index = 1
        for step in steps:
            if not step.screenshot.exists():
                continue
            if "失败" in step.result:
                continue
            add_heading(document, f"2.{section_index} {step.action}", level=2)
            add_paragraph(document, f"操作步骤：执行“{step.action}”后，系统进入相应界面或弹出对应功能窗口。", indent=True)
            add_paragraph(document, f"界面说明：{format_step_result(step.result)} 用户可在当前界面继续进行查询、录入、导入导出、提交审批或查看统计结果等操作。", indent=True)
            add_image_with_caption(document, step.screenshot, f"图{section_index} {step.action}", "本图展示该操作执行后的实际界面，用于说明页面布局、按钮位置和功能反馈。")
            section_index += 1
    elif full_test_dir is None:
        for index, shot in enumerate(MANUAL_SHOTS, start=1):
            add_heading(document, shot.title, level=2)
            add_paragraph(document, f"操作入口：{shot.entry}", indent=True)
            for step_index, step in enumerate(shot.steps, start=1):
                add_paragraph(document, f"步骤{step_index}：{step}", indent=True)
            add_paragraph(document, f"界面结果：{shot.result}", indent=True)

    git_history = get_git_history(root)
    log_img = render_terminal_screenshot(
        "git log --oneline --graph --decorate --all -n 12",
        str(git_history["graph"]),
        ASSET_DIR / "git-log-overview.png",
        "Git 提交历史截图",
    )
    show_img = render_terminal_screenshot(
        f"git show --stat --oneline {str(git_history['last']).split('|', 3)[1]}",
        str(git_history["show"]),
        ASSET_DIR / "git-latest-commit.png",
        "Git 最新提交截图",
    )

    add_heading(document, "第三章 开发过程记录")
    add_paragraph(document, "本项目在 Git 仓库中保留了连续提交记录。为增强材料的完整性，现将 Git 提交历史和最近一次提交详情作为开发过程辅助证明整合到本使用说明中。", indent=True)
    add_paragraph(document, f"Git 提交总数：{git_history['count']}。", indent=True)
    add_paragraph(document, f"首次提交：{git_history['first']}。", indent=True)
    add_paragraph(document, f"最新提交：{git_history['last']}。", indent=True)
    add_image_with_caption(document, log_img, "图49 Git 提交历史截图", "该截图展示了项目从初始化到多阶段功能改造的连续提交轨迹，可用于说明系统存在真实、连续的开发过程。")
    add_image_with_caption(document, show_img, "图50 Git 最新提交详情截图", "该截图展示了最近一次提交的变更统计，可作为功能迭代与代码更新的补充证明。")

    add_heading(document, "第四章 使用注意事项")
    add_bullet(document, "首次使用前需先完成依赖安装和数据库初始化。")
    add_bullet(document, "导入 Excel 时应保证文件后缀为 xlsx 或 xls，且字段内容符合系统要求。")
    add_bullet(document, "审批页面仅展示已提交审批的数据，草稿状态数据需先从列表或表单提交。")
    add_bullet(document, "正式申报软著时，软件名称、版本号、完成日期需与申请表保持一致。")

    return save_document(document, docx_path)


def generate_design_doc(root: Path, stats: dict[str, int]) -> Path:
    docx_path = OUTPUT_DIR / f"{SOFTWARE_NAME}-设计说明.docx"
    document = Document()
    configure_normal_style(document, "宋体", 10.5, 20)
    set_page_margins(document, 2.54, 2.54, 2.54, 2.54)
    set_header_text(document, f"{SOFTWARE_NAME}{VERSION}")

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(f"{SOFTWARE_NAME}设计说明书")
    set_run_font(run, "黑体", 18)
    run.bold = True

    add_heading(document, "1 系统概述")
    add_paragraph(document, "本系统采用前后端分离架构，面向高校党建档案业务场景，覆盖入党积极分子、发展对象、预备党员三个阶段的数据管理。前端使用 React、TypeScript、Ant Design 和 ECharts；后端使用 Express、Prisma 和 SQLite；共享模块统一维护类型、常量和校验规则。", indent=True)

    add_heading(document, "2 功能模块设计")
    add_bullet(document, "综合首页模块：展示平台总览数据和阶段入口。")
    add_bullet(document, "看板分析模块：提供多维统计图表。")
    add_bullet(document, "档案管理模块：支持新增、编辑、查询、删除、导入和导出。")
    add_bullet(document, "审批管理模块：支持提交审批、审批处理和记录追踪。")
    add_bullet(document, "测试数据模块：支持批量生成和清理模拟数据。")

    add_heading(document, "3 数据与接口设计")
    add_table(
        document,
        [
            ("源码文件数量", str(stats["file_count"])),
            ("源码总行数", str(stats["total_lines"])),
            ("非空源码行数", str(stats["nonblank_lines"])),
            ("数据库", "SQLite"),
            ("后端接口风格", "REST API"),
        ],
        ("项目", "内容"),
    )

    add_heading(document, "4 结论")
    add_paragraph(document, "该系统已形成较完整的业务闭环，具备数据录入、审批、统计、导入导出和辅助测试能力，可作为独立应用软件整理软件著作权申请材料。", indent=True)

    return save_document(document, docx_path)


def render_terminal_screenshot(command_text: str, content_text: str, output_path: Path, title: str) -> Path:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    width = 1600
    padding = 40
    line_gap = 10
    title_height = 70
    ui_font_path = Path("C:/Windows/Fonts/msyh.ttc")
    fallback_font_path = Path("C:/Windows/Fonts/simsun.ttc")
    chosen_font = ui_font_path if ui_font_path.exists() else fallback_font_path
    mono = ImageFont.truetype(str(chosen_font), 24) if chosen_font.exists() else ImageFont.load_default()
    title_font = ImageFont.truetype(str(chosen_font), 26) if chosen_font.exists() else ImageFont.load_default()

    content_lines = [f"PS {REPO_ROOT}> {command_text}", *content_text.splitlines()]
    line_height = 32
    height = title_height + padding * 2 + len(content_lines) * (line_height + line_gap)
    image = Image.new("RGB", (width, height), "#0d1117")
    draw = ImageDraw.Draw(image)

    draw.rectangle((0, 0, width, title_height), fill="#161b22")
    draw.text((padding, 18), title, font=title_font, fill="#e6edf3")

    y = title_height + padding
    for line in content_lines:
        fill = "#7ee787" if line.startswith("PS ") else "#c9d1d9"
        draw.text((padding, y), line, font=mono, fill=fill)
        y += line_height + line_gap

    image.save(output_path)
    return output_path


def generate_git_record_doc(root: Path, git_history: dict[str, object]) -> tuple[Path, list[Path]]:
    log_img = render_terminal_screenshot(
        "git log --oneline --graph --decorate --all -n 12",
        str(git_history["graph"]),
        ASSET_DIR / "git-log-overview.png",
        "Git 提交历史截图",
    )
    show_img = render_terminal_screenshot(
        f"git show --stat --oneline {str(git_history['last']).split('|', 3)[1]}",
        str(git_history["show"]),
        ASSET_DIR / "git-latest-commit.png",
        "Git 最新提交截图",
    )

    docx_path = OUTPUT_DIR / "Git开发过程记录.docx"
    document = make_document(EXPLANATION_TEMPLATE)
    clear_document_body(document)
    set_header_text(document, f"{SOFTWARE_NAME}{VERSION}")
    configure_normal_style(document, "宋体", 10.5, 20)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Git开发过程记录")
    set_run_font(run, "黑体", 18)
    run.bold = True

    add_heading(document, "1 开发过程说明")
    add_paragraph(document, "本项目在 Git 仓库中保留了连续提交记录，可作为软件开发过程的辅助证明材料。以下截图直接基于 Git 命令输出生成，用于说明版本演进和关键提交情况。", indent=True)
    add_table(
        document,
        [
            ("提交总数", str(git_history["count"])),
            ("首次提交", str(git_history["first"])),
            ("最新提交", str(git_history["last"])),
        ],
        ("项目", "内容"),
    )

    add_heading(document, "2 Git提交截图")
    add_image_with_caption(document, log_img, "图1 Git 提交历史截图", "该截图展示了项目从初始化、共享模块、后端接口、前端页面、审批流程到多阶段改造的连续提交轨迹。")
    add_image_with_caption(document, show_img, "图2 Git 最新提交详情截图", "该截图展示了最近一次提交的统计信息，可辅助证明代码变更与功能迭代过程。")

    add_heading(document, "3 提交时间线")
    for line in git_history["lines"]:
        commit_date, sha, author, subject = str(line).split("|", 3)
        add_paragraph(document, f"{commit_date}  #{sha}  {subject}（{author}）", indent=True)

    return save_document(document, docx_path), [log_img, show_img]


def generate_markdown_files(stats: dict[str, int]) -> tuple[Path, Path, Path]:
    readme = OUTPUT_DIR / "README.md"
    checklist = OUTPUT_DIR / "材料清单与提交建议.md"
    apply_info = OUTPUT_DIR / "软著申请信息建议.md"

    readme.write_text(
        "\n".join(
            [
                f"# {SOFTWARE_NAME} 软著材料",
                "",
                "## 生成文件",
                f"- `{SOFTWARE_NAME}-代码.docx`",
                f"- `{SOFTWARE_NAME}-代码.txt`",
                f"- `{SOFTWARE_NAME}-使用说明.docx`",
                f"- `{SOFTWARE_NAME}-设计说明.docx`",
                "- `Git开发过程记录.docx`",
                "- `材料清单与提交建议.md`",
                "- `软著申请信息建议.md`",
                "",
                "## 说明",
                f"- 当前统计源码文件 {stats['file_count']} 个。",
                f"- 原始源码总行数 {stats['total_lines']} 行，非空行 {stats['nonblank_lines']} 行。",
                f"- 代码文档按最新版模板生成，正文严格输出 {CODE_TOTAL_LINES} 行。",
            ]
        ),
        encoding="utf-8",
    )

    checklist.write_text(
        "\n".join(
            [
                f"# {SOFTWARE_NAME} 材料清单与提交建议",
                "",
                "## 已准备文件",
                f"- {SOFTWARE_NAME}-代码.docx",
                f"- {SOFTWARE_NAME}-使用说明.docx",
                f"- {SOFTWARE_NAME}-设计说明.docx",
                "- Git开发过程记录.docx",
                "",
                "## 建议补充材料",
                "- 软件著作权登记申请表",
                "- 申请人身份证明或营业执照",
                "- 若为合作开发，补充合作开发协议",
                "- 若由代理人办理，补充授权委托书",
            ]
        ),
        encoding="utf-8",
    )

    apply_info.write_text(
        "\n".join(
            [
                f"# {SOFTWARE_NAME} 软著申请信息建议",
                "",
                f"- 软件全称：{SOFTWARE_NAME}",
                f"- 软件简称：{SOFTWARE_SHORT_NAME}",
                f"- 版本号：{VERSION}",
                f"- 开发完成日期建议：{COMPLETION_DATE}",
                "- 软件分类：应用软件",
                "- 开发方式：独立开发或合作开发（按实际情况填写）",
                "- 代码文档：按最新版模板整理为 60 页、每页 50 行",
                "- 开发过程佐证：建议附 Git开发过程记录.docx",
            ]
        ),
        encoding="utf-8",
    )

    return readme, checklist, apply_info


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ASSET_DIR.mkdir(parents=True, exist_ok=True)

    stats = compute_repo_stats(REPO_ROOT)
    git_history = get_git_history(REPO_ROOT)
    full_test_dir = find_full_test_dir(REPO_ROOT)

    code_txt, code_docx = generate_code_doc(REPO_ROOT, stats)
    manual_doc = generate_manual_doc(REPO_ROOT, full_test_dir)
    design_doc = generate_design_doc(REPO_ROOT, stats)
    git_doc, git_images = generate_git_record_doc(REPO_ROOT, git_history)
    readme, checklist, apply_info = generate_markdown_files(stats)

    generated = [
        code_txt,
        code_docx,
        manual_doc,
        design_doc,
        git_doc,
        *git_images,
        readme,
        checklist,
        apply_info,
    ]
    print("Generated files:")
    for path in generated:
        print(path.relative_to(REPO_ROOT).as_posix())


if __name__ == "__main__":
    main()
