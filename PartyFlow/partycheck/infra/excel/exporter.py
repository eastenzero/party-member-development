"""
exporter.py — 批量导出与目录生成模块

支持拆分后的文件批量导出，自动创建目录结构。
"""

import os
from typing import List, Dict, Any, Optional
from datetime import date
from dataclasses import dataclass, field

from infra.excel.writer import write_data_to_excel


@dataclass
class ExportResult:
    """导出结果"""
    success: bool = True
    output_dir: str = ""
    files_created: List[str] = field(default_factory=list)
    message: str = ""


def export_split_tables(
    split_groups: Dict[str, List[Dict[str, Any]]],
    output_dir: str,
    table_type_name: str = "",
    dimension_name: str = "",
    columns: Optional[List[str]] = None,
) -> ExportResult:
    """
    将拆分后的数据导出为多个 Excel 文件。

    Args:
        split_groups: 拆分后的数据 {分组名: 数据列表}
        output_dir: 输出根目录
        table_type_name: 表格类型名（用于文件命名）
        dimension_name: 拆分维度名（如"学院"、"班级"）
        columns: 指定输出列

    Returns:
        ExportResult
    """
    result = ExportResult(output_dir=output_dir)
    today = date.today().strftime("%Y-%m-%d")

    try:
        os.makedirs(output_dir, exist_ok=True)
    except Exception as e:
        result.success = False
        result.message = f"无法创建输出目录: {e}"
        return result

    for group_name, group_data in split_groups.items():
        # 创建子目录
        safe_name = group_name.replace("/", "_").replace("\\", "_").strip()
        group_dir = os.path.join(output_dir, safe_name)
        os.makedirs(group_dir, exist_ok=True)

        # 生成文件名
        file_name = f"{table_type_name}_{safe_name}_{today}.xlsx"
        file_path = os.path.join(group_dir, file_name)

        # 写入
        title = f"{table_type_name} - {group_name}"
        success = write_data_to_excel(group_data, file_path, title=title, columns=columns)

        if success:
            result.files_created.append(file_path)
        else:
            result.success = False

    result.message = f"已导出 {len(result.files_created)} 个文件到 {output_dir}"
    return result
