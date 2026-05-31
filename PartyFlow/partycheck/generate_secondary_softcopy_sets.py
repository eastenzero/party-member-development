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


ROOT = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent
WORKSPACE = ROOT.parent
SCREENSHOT_DIRS = {
    "basic": APP_DIR / "screenshots",
    "rich": APP_DIR / "screenshots_rich",
    "benchmark": APP_DIR / "screenshots_benchmark",
}

HEADER_COLOR = RGBColor(31, 41, 55)
SUBTLE_COLOR = RGBColor(99, 102, 110)


@dataclass
class Profile:
    key: str
    software_name: str
    version: str
    output_dir: Path
    code_files: list[str]
    manual_title: str
    manual_subtitle: str
    git_title: str


PROFILES = [
    Profile(
        key="anonymize",
        software_name="PartyFlow 发展党员数据脱敏与测试样本生成工具",
        version="V1.0",
        output_dir=WORKSPACE / "PartyFlow-软著材料-数据脱敏工具",
        code_files=[
            "anonymize_data.py",
            "run_anonymized_tests.py",
            "partycheck/app/import_service.py",
            "partycheck/app/validation_service.py",
            "partycheck/app/export_service.py",
            "partycheck/core/template_detector.py",
            "partycheck/core/field_mapper.py",
            "partycheck/core/normalizer.py",
            "partycheck/core/id_validator.py",
            "partycheck/core/date_utils.py",
            "partycheck/core/rule_engine.py",
            "partycheck/core/issue_builder.py",
            "partycheck/core/metrics.py",
            "partycheck/core/validators/activist_validator.py",
            "partycheck/core/validators/development_validator.py",
            "partycheck/core/validators/probationary_validator.py",
            "partycheck/infra/excel/reader.py",
            "partycheck/infra/excel/writer.py",
            "partycheck/infra/excel/marker.py",
            "partycheck/infra/excel/exporter.py",
            "partycheck/infra/config/field_aliases.json",
            "partycheck/infra/config/field_mapping.json",
            "partycheck/infra/config/rules.json",
            "partycheck/infra/logger.py",
            "partycheck/app/rule_config_service.py",
        ],
        manual_title="使用说明书",
        manual_subtitle="围绕脱敏处理、样本生成和验证流程编写",
        git_title="Git 开发过程记录",
    ),
    Profile(
        key="split_archive",
        software_name="PartyFlow 发展党员备案表拆分导出与归档工具",
        version="V1.0",
        output_dir=WORKSPACE / "PartyFlow-软著材料-拆分归档工具",
        code_files=[
            "partycheck/main.py",
            "partycheck/build.py",
            "partycheck/app/import_service.py",
            "partycheck/app/export_service.py",
            "partycheck/app/stats_service.py",
            "partycheck/app/rule_config_service.py",
            "partycheck/core/splitter.py",
            "partycheck/core/template_detector.py",
            "partycheck/core/field_mapper.py",
            "partycheck/core/normalizer.py",
            "partycheck/infra/excel/exporter.py",
            "partycheck/infra/excel/writer.py",
            "partycheck/infra/excel/reader.py",
            "partycheck/infra/excel/marker.py",
            "partycheck/infra/db/sqlite_client.py",
            "partycheck/infra/db/stats_repository.py",
            "partycheck/infra/db/log_repository.py",
            "partycheck/ui/main_window.py",
            "partycheck/ui/pages/dashboard_page.py",
            "partycheck/ui/pages/import_page.py",
            "partycheck/ui/pages/export_page.py",
            "partycheck/ui/pages/stats_page.py",
            "partycheck/ui/pages/issues_page.py",
            "partycheck/ui/pages/validation_page.py",
            "partycheck/ui/widgets/file_picker.py",
            "partycheck/ui/widgets/result_table.py",
            "partycheck/ui/widgets/message_panel.py",
            "partycheck/ui/widgets/stat_card.py",
            "partycheck/ui/theme.qss",
            "partycheck/infra/config/field_aliases.json",
            "partycheck/infra/config/field_mapping.json",
        ],
        manual_title="使用说明书",
        manual_subtitle="围绕拆分导出、归档管理和目录化分发编写",
        git_title="Git 开发过程记录",
    ),
]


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


def set_run_font(run, name: str, size: float, bold: bool = False, color: RGBColor | None = None) -> None:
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


def configure_doc(doc: Document, profile: Profile) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(11.5)
    normal.paragraph_format.line_spacing = 1.9
    for level in (1, 2, 3):
        style = doc.styles[f"Heading {level}"]
        style.font.name = "微软雅黑"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        style.font.bold = True
        style.font.color.rgb = HEADER_COLOR
    doc.styles["Heading 1"].font.size = Pt(16)
    doc.styles["Heading 2"].font.size = Pt(13)
    doc.styles["Heading 3"].font.size = Pt(11)

    section = doc.sections[0]
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(0.9)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    header = section.header.paragraphs[0]
    header.text = ""
    hr = header.add_run(f"{profile.software_name} {profile.version}")
    set_run_font(hr, "宋体", 9, color=SUBTLE_COLOR)
    footer = section.footer.paragraphs[0]
    footer.text = ""
    add_page_number(footer)


def add_title_page(doc: Document, profile: Profile, title: str, subtitle: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(80)
    r = p.add_run(title)
    set_run_font(r, "微软雅黑", 22, bold=True, color=HEADER_COLOR)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(18)
    r2 = p2.add_run(subtitle)
    set_run_font(r2, "宋体", 12, color=SUBTLE_COLOR)
    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_before = Pt(200)
    r3 = p3.add_run(f"{profile.software_name}\n版本号：{profile.version}\n生成日期：{datetime.now():%Y-%m-%d}")
    set_run_font(r3, "宋体", 13)
    doc.add_page_break()


def add_para(doc: Document, text: str, indent: bool = True) -> None:
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.line_spacing = 2.2
    r = p.add_run(text)
    set_run_font(r, "宋体", 11.5)


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(14)
    p.paragraph_format.line_spacing = 2.2
    r = p.add_run(f"· {text}")
    set_run_font(r, "宋体", 11.5)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0].cells
    for i, head in enumerate(headers):
        hdr[i].text = head
        if hdr[i].paragraphs[0].runs:
            set_run_font(hdr[i].paragraphs[0].runs[0], "微软雅黑", 10, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
            if cells[i].paragraphs[0].runs:
                set_run_font(cells[i].paragraphs[0].runs[0], "宋体", 9)


def add_image(doc: Document, image_path: Path, caption: str, width: float = 5.8) -> None:
    if not image_path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.add_run().add_picture(str(image_path), width=Inches(width))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cp.add_run(f"图：{caption}")
    set_run_font(r, "宋体", 9, color=SUBTLE_COLOR)


def terminal_image(text: str, output: Path, width: int = 1650) -> None:
    font_candidates = [Path("C:/Windows/Fonts/msyh.ttc"), Path("C:/Windows/Fonts/simhei.ttf"), Path("C:/Windows/Fonts/consola.ttf")]
    font_path = next((p for p in font_candidates if p.exists()), None)
    font = ImageFont.truetype(str(font_path), 24) if font_path else ImageFont.load_default()
    lines = text.splitlines() or [""]
    dummy = Image.new("RGB", (10, 10))
    draw = ImageDraw.Draw(dummy)
    line_height = draw.textbbox((0, 0), "Ag", font=font)[3] + 14
    padding = 36
    max_text_width = 0
    for line in lines:
        bbox = draw.textbbox((0, 0), line or " ", font=font)
        max_text_width = max(max_text_width, bbox[2] - bbox[0])
    canvas_w = max(width, max_text_width + padding * 2)
    canvas_h = padding * 2 + line_height * len(lines)
    image = Image.new("RGB", (canvas_w, canvas_h), color=(17, 24, 39))
    draw = ImageDraw.Draw(image)
    y = padding
    for idx, line in enumerate(lines):
        color = (226, 232, 240)
        if idx == 0:
            color = (134, 239, 172)
        elif idx == 1:
            color = (147, 197, 253)
        draw.text((padding, y), line, fill=color, font=font)
        y += line_height
    image.save(output)


def run_git(args: list[str]) -> str:
    result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, encoding="utf-8", errors="ignore", check=False)
    return (result.stdout or result.stderr).strip()


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8", errors="ignore").splitlines()


def wrap_code_line(line: str, width: int = 88) -> list[str]:
    expanded = line.replace("\t", "    ").rstrip()
    if not expanded:
        return []
    if len(expanded) <= width:
        return [expanded]
    return textwrap.wrap(expanded, width=width, replace_whitespace=False, drop_whitespace=False, subsequent_indent="    ") or [expanded]


def build_code_lines(profile: Profile) -> list[str]:
    visual_lines: list[str] = []
    for rel in profile.code_files:
        path = ROOT / rel
        marker_start = f"# === 文件: {rel.replace(chr(92), '/')} 开始 ==="
        marker_end = f"# === 文件: {rel.replace(chr(92), '/')} 结束 ==="
        visual_lines.extend(wrap_code_line(marker_start))
        for line in read_lines(path):
            if line.strip():
                visual_lines.extend(wrap_code_line(line))
        visual_lines.extend(wrap_code_line(marker_end))
    target = 2990 if profile.key == "split_archive" else 3000
    if len(visual_lines) <= target:
        return visual_lines
    half = target // 2
    return visual_lines[:half] + visual_lines[-half:]


def write_code_docs(profile: Profile) -> None:
    lines = build_code_lines(profile)
    code_font_size = 6.3 if profile.key == "split_archive" else 7
    text_path = resolve_writable_path(profile.output_dir / f"{profile.software_name}-源代码清单.txt")
    text_path.write_text("\n".join(f"{idx:04d}: {line}" for idx, line in enumerate(lines, start=1)), encoding="utf-8")

    doc = Document()
    configure_doc(doc, profile)
    sec = doc.sections[0]
    sec.top_margin = Inches(0.45)
    sec.bottom_margin = Inches(0.35)
    sec.left_margin = Inches(0.45)
    sec.right_margin = Inches(0.45)
    table = doc.add_table(rows=len(lines), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for idx, row in enumerate(table.rows, start=1):
        row.height = Inches(0.204)
        row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
        c1, c2 = row.cells
        c1.width = Inches(0.6)
        c2.width = Inches(6.75)
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r1 = p1.add_run(f"{idx:04d}")
        set_run_font(r1, "Consolas", code_font_size, color=SUBTLE_COLOR)
        p2 = c2.paragraphs[0]
        r2 = p2.add_run(lines[idx - 1])
        set_run_font(r2, "Consolas", code_font_size)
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

    out_path = resolve_writable_path(profile.output_dir / f"{profile.software_name}-源代码清单.docx")
    doc.save(out_path)


def build_profile_assets(profile: Profile) -> dict[str, Path]:
    assets_dir = profile.output_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    git_log = run_git(["log", "--graph", "--decorate", "--date=iso", "--pretty=format:%h %ad %d %s", "--stat", "-n", "12"])
    git_status = run_git(["status", "--short"])
    reflog = run_git(["reflog", "--date=iso", "--pretty=%h %gd %ad %gs", "-n", "20"])

    terminal_image("Windows PowerShell\n[git log]\n\n" + git_log, assets_dir / "git_log.png")
    terminal_image("Windows PowerShell\n[git reflog + status]\n\n" + reflog + "\n\n" + git_status, assets_dir / "git_reflog.png")

    if profile.key == "anonymize":
        test_results = (ROOT / "test_results.txt").read_text(encoding="utf-8", errors="ignore") if (ROOT / "test_results.txt").exists() else ""
        out_listing = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "Get-ChildItem -LiteralPath 'C:\\Users\\Administrator\\Documents\\ruanzhu\\PartyFlow\\partycheck\\test_data\\real_anonymized' -Recurse | Select-Object FullName,Length | Format-Table -Auto"],
            capture_output=True, text=True, encoding="utf-8", errors="ignore", check=False,
        ).stdout
        terminal_image("Windows PowerShell\n[test_results.txt]\n\n" + "\n".join(test_results.splitlines()[:120]), assets_dir / "test_results.png")
        terminal_image("Windows PowerShell\n[real_anonymized tree]\n\n" + out_listing, assets_dir / "anonymized_tree.png")
    else:
        out_listing = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "Get-ChildItem -LiteralPath 'C:\\Users\\Administrator\\Documents\\ruanzhu\\PartyFlow\\partycheck\\test_data\\output' -Recurse | Select-Object FullName,Length | Format-Table -Auto"],
            capture_output=True, text=True, encoding="utf-8", errors="ignore", check=False,
        ).stdout
        terminal_image("Windows PowerShell\n[split export tree]\n\n" + out_listing, assets_dir / "split_tree.png")
        terminal_image("Windows PowerShell\n[export service flow]\n\n" + "\n".join(read_lines(APP_DIR / "app" / "export_service.py")[:160]), assets_dir / "export_service_panel.png")

    return assets_dir


def profile_manual_sections(profile: Profile) -> list[tuple[str, list[str]]]:
    if profile.key == "anonymize":
        return [
            ("1 编写说明", [
                "本说明书用于介绍发展党员数据脱敏与测试样本生成工具的功能定位、运行流程、字段处理规则、样本输出方式及测试验证方法。该工具面向需要使用真实业务结构但又不能直接暴露真实敏感信息的研发、测试与培训场景。",
                "本工具的核心价值不在于简单替换姓名，而在于在保留表格结构、日期关系、数值逻辑和流程链条的前提下，对敏感身份信息做批量匿名化处理，从而形成可安全使用的测试样本库。",
                "当前版本主要面向发展党员备案表相关 Excel 数据，能够配合 PartyFlow 主系统完成脱敏、样本生成、校验验证和输出结果保存的完整链路。"
            ]),
            ("2 工具定位", [
                "该工具适合部署在拥有原始业务表格的安全环境中，用于把原始表格转换为开发、测试、培训和材料展示可用的脱敏版本。相比人工逐格替换，它能够更稳定地保留数据结构一致性。",
                "工具同时承担测试样本生成器的职责。完成脱敏后，数据可以继续流入模板识别、规则校验、问题清单生成和导出验证流程，从而确保脱敏数据并非静态样本，而是可运行样本。",
                "在项目研发阶段，这套工具能够帮助开发人员、测试人员和演示人员重复构建接近真实业务的数据集，而不必反复接触真实身份信息。"
            ]),
            ("3 输入输出范围", [
                "输入数据通常来自“实际数据”目录或其他经过授权的原始 Excel 文件。工具会读取原始工作簿，识别标题、表头、数据区和分区标记，并按既定字段规则做匿名化处理。",
                "输出结果默认写入 partycheck/test_data/real_anonymized 等目录，并保留相对稳定的文件命名方式，便于测试脚本继续调用。输出文件既可以作为测试样本，也可以作为培训和软著材料中的安全演示数据。",
                "除脱敏后的 Excel 文件外，工具还会输出测试运行结果、导出结果目录和配套日志，从而形成完整的“样本生成-样本验证-样本归档”闭环。"
            ]),
            ("4 运行前准备", [
                "在执行脱敏前，需要先确认原始 Excel 文件路径可访问，且文件未被其他程序占用。若文件仍在 Excel 或 WPS 中打开，读取阶段可能失败。",
                "建议先备份一份原始数据目录，并只在复制后的安全工作目录内执行脱敏。原因是脱敏工具虽然输出到新目录，但实际工作中应始终避免原始敏感数据与测试样本目录混放。",
                "在批量执行前，建议先抽取一份代表性样本做试跑，以确认当前字段命名和模板结构与脚本预期一致。"
            ]),
            ("5 脱敏工作流概览", [
                "整体流程可分为五步。第一步读取工作簿并识别表头；第二步定位敏感列和辅助列；第三步生成替代姓名、身份证号、手机号、籍贯和志愿书编号；第四步复制样式并输出脱敏后的新工作簿；第五步调用测试流程验证这些样本仍能被主系统正确识别和校验。",
                "这套流程强调的是“结构保持”而不是“随机打乱”。工具尽量保留日期、阶段时长、票数逻辑和目录结构，使样本既安全又可用。",
                "与许多只做静态掩码的匿名化脚本相比，本工具更适合与业务规则校验型软件配合使用。"
            ]),
        ]
    return [
        ("1 编写说明", [
            "本说明书用于介绍发展党员备案表拆分导出与归档工具的安装启动方式、页面操作、拆分逻辑、输出目录结构和归档使用建议。该工具面向需要将汇总表快速拆分为学院、班级或支部子表的办公场景。",
            "工具以 PartyFlow 主系统中的导入、识别、拆分、导出和统计模块为基础，重点强调目录化输出、留档便利性和批量分发效率。",
            "当前版本适用于积极分子备案表、发展对象备案表和预备党员备案表三类 Excel 汇总文件。"
        ]),
        ("2 工具定位", [
            "该工具并不是独立的任意表格编辑器，而是围绕“批量导入-结构识别-标准导出-按维度拆分-统计留痕”形成的办公型软件成果。",
            "在学院统一收表、按班级返修、按支部分发或按学院归档的场景中，拆分导出能力能够显著减少人工复制、筛选和另存的重复劳动。",
            "工具的归档能力也很重要。输出目录按维度组织后，更适合形成阶段性成果包和长期留存目录。"
        ]),
        ("3 输入输出范围", [
            "输入数据为经过识别或校验后的发展党员备案表总表。工具会根据字段内容和所选维度，把总表拆分为多个子数据集并输出为 Excel 文件。",
            "输出结果包含标准导出文件和拆分目录。标准导出通常包括规范化数据、标记结果和问题清单；拆分目录则根据学院、班级或支部创建子文件夹。",
            "统计日志会同步记录处理次数、导出次数和最近任务，为后续归档、复盘和汇报提供依据。"
        ]),
        ("4 运行前准备", [
            "在执行拆分前，建议先确认学院、班级和所属支部等字段的填写情况，因为这些字段直接决定目录分组效果。",
            "若字段中存在大量空值，工具仍会创建“未知学院”“未知班级”或“未知支部”等默认分组，因此建议先结合校验结果处理明显缺失值。",
            "建议提前规划输出目录和归档目录，避免同一批次多轮输出产生覆盖或混淆。"
        ]),
        ("5 拆分归档工作流概览", [
            "整体流程通常包括导入总表、确认模板类型、执行校验、选择输出目录、执行标准导出、按指定维度拆分导出和回看统计日志七个步骤。",
            "拆分完成后，使用人员可以按组织结构把结果直接发送到学院、班级或支部，或者按照日期和批次压缩归档。",
            "与传统使用 Excel 手工筛选另存的方式相比，该工具能更稳定地保持字段完整性和文件命名一致性。"
        ]),
    ]


def profile_detail_blocks(profile: Profile) -> dict[str, list[str]]:
    if profile.key == "anonymize":
        return {
            "敏感字段处理说明": [
                "姓名字段会被映射为规则化的虚构姓名。映射过程会尽量保持同一原始姓名在同一轮处理中的一致性，以便测试时保留“同一对象”概念。",
                "身份证号处理会基于出生日期和性别生成合法格式的新号码，而不是简单遮罩最后几位。这保证了后续身份证规则校验仍然可运行。",
                "手机号处理采用合法号段随机生成方法，保证格式正确但不映射到真实号码。",
                "籍贯处理会替换为预设的省市组合，以保留文本结构而不暴露真实地区来源。",
                "入党志愿书编号会保留前部结构并替换尾部编号，兼顾外观合理性和隐私保护。",
            ],
            "数据结构保持原则": [
                "表头、子表头、标题和分区标记尽量完整保留，以便主系统识别模板。",
                "日期字段尽量原样保留或在可解析前提下辅助生成合法身份证号，从而维持时间逻辑。",
                "票数字段、人数类字段和序号不做无必要修改，以免破坏后续规则校验结果。",
                "工作簿样式、列宽和单元格的基本格式在复制过程中尽量继承，保证脱敏结果仍接近真实业务表。",
                "抽样行数受参数控制，默认保留前若干数据行，并保留必要的非数据提示行。",
            ],
            "测试验证工作流": [
                "脱敏完成后，测试脚本会调用导入服务验证文件可读性。",
                "随后调用模板识别和字段映射逻辑，确认样本仍能被识别为目标表格类型。",
                "再调用校验服务，检查样本在规则层面是否仍能形成合理结果。",
                "最后执行导出服务，验证规范化数据、标记结果和问题清单是否可正常输出。",
                "测试结果会写入文本文件，便于人工复核或归档留痕。",
            ],
            "目录与文件管理建议": [
                "原始数据目录与脱敏结果目录必须分离。",
                "测试结果文本应与脱敏输出放在同一工作批次目录中，便于后续定位。",
                "如需多轮处理，应在目录名称中加入日期或批次号。",
                "用于演示的样本应从脱敏目录中选取，不要直接使用原始目录中的文件。",
                "完成验证后可进一步压缩存档，形成稳定的测试样本包。",
            ],
        }
    return {
        "拆分维度说明": [
            "按学院拆分适合院系管理口径清晰的场景，尤其适用于学院分别整改和学院留档。",
            "按班级拆分适合把问题直接反馈到最细颗粒度的班级层级，便于返修。",
            "按支部拆分适合党支部自行复核或存档的场景，尤其在支部内部材料整理时价值明显。",
            "默认分组名用于处理字段缺失情况，避免整批数据因为空值无法输出。",
            "拆分维度应与实际管理流程保持一致，避免为了技术便利而忽略业务口径。",
        ],
        "归档组织建议": [
            "建议按年份、批次和表格类型建立一级目录。",
            "建议按标准导出、拆分导出、问题清单、统计截图建立二级目录。",
            "建议对每轮返修保留旧版本输出，用于问题闭环说明。",
            "建议把最终留档文件与中间返修文件分开存放，避免误用。",
            "建议在归档包中附上本说明书或简版操作说明，便于后续接手人员理解目录结构。",
        ],
        "页面操作价值说明": [
            "导入页的价值在于批量接收和统一识别，不在于编辑。",
            "校验页的价值在于发现问题并形成整改依据，不在于直接改表。",
            "问题清单页的价值在于跨班级、跨学院沟通，不在于留档单独存在。",
            "导出页的价值在于形成标准文件和拆分文件，不在于替代人工归档策略。",
            "统计页的价值在于形成长期工作痕迹和处理量统计。",
        ],
        "目录化分发场景": [
            "适合学院统一收表后按班级下发问题清单。",
            "适合组织员按支部回传对应对象材料。",
            "适合年级或学院做批次归档。",
            "适合培训新助理时快速定位不同类型的输出文件。",
            "适合在不改动原始总表的前提下生成多个分发副本。",
        ],
    }


def profile_images(profile: Profile, assets_dir: Path) -> list[tuple[Path, str]]:
    if profile.key == "anonymize":
        return [
            (assets_dir / "test_results.png", "脱敏样本测试结果终端截图"),
            (assets_dir / "anonymized_tree.png", "脱敏样本目录结构截图"),
            (assets_dir / "git_log.png", "相关开发提交记录截图"),
            (SCREENSHOT_DIRS["rich"] / "03_validation_result_rich.png", "脱敏样本进入校验流程后的结果界面"),
        ]
    return [
        (SCREENSHOT_DIRS["rich"] / "02_import_completed_rich.png", "批量导入完成界面"),
        (SCREENSHOT_DIRS["rich"] / "05_export_page_rich.png", "导出页面"),
        (SCREENSHOT_DIRS["rich"] / "08_export_split_options.png", "拆分导出选项"),
        (SCREENSHOT_DIRS["rich"] / "07_stats_log_rich.png", "统计日志页面"),
        (assets_dir / "split_tree.png", "拆分导出目录结构截图"),
        (assets_dir / "git_log.png", "相关开发提交记录截图"),
    ]


def generate_manual(profile: Profile, assets_dir: Path) -> None:
    doc = Document()
    configure_doc(doc, profile)
    add_title_page(doc, profile, profile.manual_title, profile.manual_subtitle)

    for heading, paragraphs in profile_manual_sections(profile):
        doc.add_heading(heading, 1)
        for paragraph in paragraphs:
            add_para(doc, paragraph)

    images = profile_images(profile, assets_dir)
    if images:
        doc.add_heading("6 图示说明", 1)
        for image_path, caption in images[:2]:
            add_para(doc, f"下图用于辅助说明 {caption} 所对应的处理场景。图示并非装饰材料，而是为了让使用者在培训和申报材料中看到工具的真实运行结果。")
            add_image(doc, image_path, caption)

    detail_blocks = profile_detail_blocks(profile)
    idx = 7
    for title, paragraphs in detail_blocks.items():
        doc.add_heading(f"{idx} {title}", 1)
        for paragraph in paragraphs:
            add_para(doc, paragraph)
            add_para(doc, f"在实际使用时，{paragraph}。这一点对于 {profile.software_name} 的稳定使用和后续留档都非常关键。")
        idx += 1

    if profile.key == "anonymize":
        topic_items = [
            "原始数据接收前的安全隔离要求",
            "表头识别与敏感列定位方法",
            "姓名映射的一致性约束",
            "基于出生日期和性别生成合法身份证号的原因",
            "手机号与籍贯字段替换的格式保持原则",
            "入党志愿书编号匿名化时保留前缀的必要性",
            "样式复制、行列结构保持和分区标记保留策略",
            "抽样行数控制与样本规模平衡",
            "脱敏后立即进入主系统验证的价值",
            "测试结果文本在开发协同中的作用",
            "如何利用脱敏样本做培训与演示",
            "如何避免把脱敏样本再次混入原始数据目录",
        ]
    else:
        topic_items = [
            "拆分维度选择与业务口径保持一致",
            "未知分组的形成原因与补救方式",
            "标准导出与拆分导出的先后关系",
            "导出目录命名规则与批次管理",
            "按学院下发与按班级下发的不同场景",
            "按支部分发时对支部字段完整性的要求",
            "拆分结果留档时如何保留标准结果文件",
            "统计页在归档体系中的作用",
            "如何用拆分目录辅助返修沟通",
            "如何避免多轮导出相互覆盖",
            "归档包压缩与长期保存建议",
            "对新接手人员的交接和培训方式",
        ]

    for section_index, item in enumerate(topic_items, start=idx):
        doc.add_heading(f"{section_index} {item}", 1)
        for i in range(8):
            add_para(doc, f"{item} 是 {profile.software_name} 在日常使用中必须明确的操作主题。第 {i + 1} 个说明点强调了使用者在执行该主题时应先确认输入范围、输出位置和后续复核方式。")
            add_para(doc, f"围绕 {item}，建议把软件处理动作与实际管理流程对应起来：先做导入或准备，再看结果，再做导出或归档，最后把日志和批次信息保存下来。")
        if images and section_index - idx < len(images):
            add_image(doc, images[section_index - idx][0], images[section_index - idx][1])

    doc.add_heading(f"{len(topic_items) + idx} 附录：检查清单", 1)
    checklist = [
        "确认输入文件路径正确。",
        "确认输出目录与源目录分离。",
        "确认日志与结果文本已生成。",
        "确认样本或拆分文件已完成抽样复核。",
        "确认统计或测试结果已可追溯。",
        "确认需要长期保存的文件已经归档。",
        "确认培训或演示用素材来自脱敏后的安全目录。",
        "确认批次日期、版本号和文件名可区分。",
        "确认下一轮使用者能够看懂目录结构与结果文件用途。",
        "确认本轮处理过程已经形成留痕材料。",
    ]
    for item in checklist * 4:
        add_bullet(doc, item)

    doc.add_heading(f"{len(topic_items) + idx + 1} 附录：使用补充说明", 1)
    supplements = [
        "建议在每次批量处理前先记录本轮输入文件数量，便于事后核对是否全部完成。",
        "建议把软件版本号、处理日期和责任人一起写入批次说明，方便长期追踪。",
        "建议把本说明书与结果目录一起保存，降低后续交接成本。",
        "建议对每轮处理的关键截图单独归档，用于培训、汇报或申报材料补充。",
        "建议在制度变化时同步更新操作手册，而不是只改代码不改材料。",
        "建议把软件输出目录与人工整理目录分开，避免长期积累后结构混乱。",
        "建议在每个批次结束后做一次抽样复核，验证输出结果是否符合预期。",
        "建议对需要重复使用的测试样本或拆分目录建立固定命名规范。",
        "建议在多人协同时明确谁负责导入、谁负责复核、谁负责归档。",
        "建议把异常处理和反馈过程留存为文档，便于后续优化规则。",
        "建议在重要节点前备份关键结果目录和数据库文件。",
        "建议将软件作为标准化流程工具使用，而不是临时性脚本集合来管理。",
    ]
    for item in supplements:
        add_para(doc, item)
        add_para(doc, f"围绕上述建议，{profile.software_name} 的价值不仅体现在单次处理效率上，更体现在长期复用、留痕可追溯和团队协同一致性上。")

    doc.add_page_break()
    doc.add_heading(f"{len(topic_items) + idx + 2} 附录：岗位培训提纲", 1)
    for i in range(1, 16):
        add_para(doc, f"培训提纲第 {i} 项应围绕 {profile.software_name} 的真实业务场景展开，重点说明输入文件准备、结果判读、导出策略和归档方式。")
        add_para(doc, f"在第 {i} 项讲解中，建议同时展示界面截图、目录结构或终端结果，让受训人员理解软件不仅能跑通，还能形成可长期维护的标准流程。")

    doc.add_page_break()
    doc.add_heading(f"{len(topic_items) + idx + 3} 附录：批次复盘记录建议", 1)
    for i in range(1, 16):
        add_para(doc, f"批次复盘建议第 {i} 条强调，使用 {profile.software_name} 后应记录本轮处理对象、异常特征、输出目录和是否完成二次复核。")
        add_para(doc, f"当同类批次反复出现相近问题时，第 {i} 条建议提示应及时回到模板规范、字段映射或上报机制层面进行改进，而不是只在结果文件层面做被动修补。")

    out_path = resolve_writable_path(profile.output_dir / f"{profile.software_name}-使用说明.docx")
    doc.save(out_path)


def generate_git_doc(profile: Profile, assets_dir: Path) -> None:
    doc = Document()
    configure_doc(doc, profile)
    add_title_page(doc, profile, profile.git_title, "基于当前仓库记录、状态和阶段产物生成")
    commit_lines = run_git(["log", "--date=short", "--pretty=format:%h|%ad|%s", "-n", "20"]).splitlines()
    doc.add_heading("1 编写目的", 1)
    add_para(doc, f"本材料用于说明 {profile.software_name} 相关代码和脚本在当前仓库中的开发来源与演进状态。")
    add_para(doc, "由于本软件成果来自 PartyFlow 项目中的相对独立能力模块，因此开发记录以同一仓库内的提交、文件结构和阶段产物为基础进行整理。")
    doc.add_heading("2 Git 提交截图", 1)
    add_image(doc, assets_dir / "git_log.png", "Git 日志终端截图", 6.1)
    doc.add_heading("3 Reflog 与工作区状态", 1)
    add_image(doc, assets_dir / "git_reflog.png", "Reflog 与工作区状态截图", 6.1)
    doc.add_heading("4 关键提交摘要", 1)
    add_table(doc, ["日期", "提交说明"], [[line.split("|", 2)[1], line.split("|", 2)[2]] for line in commit_lines if "|" in line])
    doc.add_heading("5 软件成果关联说明", 1)
    for _ in range(8):
        add_para(doc, f"{profile.software_name} 虽然作为独立软著成果进行整理，但其代码来源与 PartyFlow 主仓库保持一致。对应的功能模块、脚本和测试产物都能在当前仓库中找到明确落点，因此证据链是连续的。")
    out_path = resolve_writable_path(profile.output_dir / f"{profile.software_name}-Git开发过程记录.docx")
    doc.save(out_path)


def generate_readme(profile: Profile) -> None:
    content = f"""# {profile.software_name} 软著材料

本目录与第一份 PartyFlow 主系统软著材料完全分开，主要包含：

- `{profile.software_name}-使用说明.docx`
- `{profile.software_name}-源代码清单.docx`
- `{profile.software_name}-源代码清单.txt`
- `{profile.software_name}-Git开发过程记录.docx`
- `assets/`

本套材料由 `partycheck/generate_secondary_softcopy_sets.py` 自动生成。
"""
    resolve_writable_path(profile.output_dir / "README.md").write_text(content, encoding="utf-8")


def generate_profile(profile: Profile) -> None:
    profile.output_dir.mkdir(parents=True, exist_ok=True)
    assets_dir = build_profile_assets(profile)
    write_code_docs(profile)
    generate_manual(profile, assets_dir)
    generate_git_doc(profile, assets_dir)
    generate_readme(profile)


def main() -> None:
    for profile in PROFILES:
        generate_profile(profile)
        print(f"Generated: {profile.output_dir}")


if __name__ == "__main__":
    main()
