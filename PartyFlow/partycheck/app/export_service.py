"""
export_service.py — 导出服务

导出问题清单 / 规范化表 / 带标记表 / 拆分子表。
"""

import os
from typing import Optional, List
from dataclasses import dataclass, field
from datetime import date

from app.validation_service import ValidationResult
from core.splitter import split_by_college, split_by_class, split_by_branch
from infra.excel.writer import write_data_to_excel
from infra.excel.marker import write_marked_excel
from infra.excel.exporter import export_split_tables
from infra.logger import logger


@dataclass
class ExportResult:
    """导出结果"""
    success: bool = True
    files: List[str] = field(default_factory=list)
    message: str = ""


class ExportService:
    """导出服务"""

    def export_all(self, val_result: ValidationResult, output_dir: str) -> ExportResult:
        """
        导出所有结果。

        Args:
            val_result: 校验结果
            output_dir: 输出目录

        Returns:
            ExportResult
        """
        result = ExportResult()
        os.makedirs(output_dir, exist_ok=True)
        today = date.today().strftime("%Y-%m-%d")

        logger.info(f"开始导出到: {output_dir}")

        # 过滤掉内部字段
        def clean_row(row):
            return {k: v for k, v in row.items() if not k.startswith("_")}

        clean_data = [clean_row(r) for r in val_result.normalized_data]

        # 1. 导出规范化后的数据
        norm_file = os.path.join(output_dir, f"规范化数据_{val_result.table_type_name}_{today}.xlsx")
        if write_data_to_excel(clean_data, norm_file, title=val_result.table_type_name):
            result.files.append(norm_file)
            logger.info(f"已导出规范化数据: {norm_file}")

        # 2. 导出带异常标记的数据
        marked_file = os.path.join(output_dir, f"校验结果_{val_result.table_type_name}_{today}.xlsx")
        if write_marked_excel(clean_data, val_result.issues, marked_file, title=val_result.table_type_name):
            result.files.append(marked_file)
            logger.info(f"已导出校验结果: {marked_file}")

        # 3. 导出问题清单
        if val_result.issue_collection and val_result.issue_collection.total > 0:
            issue_data = val_result.issue_collection.to_issue_list_data()
            issue_file = os.path.join(output_dir, f"问题清单_{val_result.table_type_name}_{today}.xlsx")
            issue_columns = ["行号", "姓名", "所属学院/班级", "表格类型",
                           "异常字段", "原始值", "异常级别", "异常原因", "修改建议", "规则依据"]
            if write_data_to_excel(issue_data, issue_file, title="问题清单", columns=issue_columns):
                result.files.append(issue_file)
                logger.info(f"已导出问题清单: {issue_file}")

        result.message = f"已导出 {len(result.files)} 个文件到 {output_dir}"
        logger.info(result.message)
        return result

    def export_split(
        self,
        val_result: ValidationResult,
        output_dir: str,
        dimension: str = "college",
    ) -> ExportResult:
        """
        按维度拆分并导出。

        Args:
            val_result: 校验结果
            output_dir: 输出目录
            dimension: 拆分维度 (college / class / branch)

        Returns:
            ExportResult
        """
        result = ExportResult()

        # 过滤内部字段
        clean_data = [{k: v for k, v in r.items() if not k.startswith("_")}
                      for r in val_result.normalized_data]

        # 拆分
        if dimension == "college":
            split_result = split_by_college(clean_data)
        elif dimension == "class":
            split_result = split_by_class(clean_data)
        elif dimension == "branch":
            split_result = split_by_branch(clean_data)
        else:
            result.success = False
            result.message = f"不支持的拆分维度: {dimension}"
            return result

        logger.info(f"按{split_result.dimension}拆分为 {split_result.group_count} 组")

        # 导出
        split_dir = os.path.join(output_dir, f"拆分导出_{split_result.dimension}")
        export_result = export_split_tables(
            split_result.groups,
            split_dir,
            table_type_name=val_result.table_type_name,
            dimension_name=split_result.dimension,
        )

        result.files = export_result.files_created
        result.success = export_result.success
        result.message = export_result.message
        return result
