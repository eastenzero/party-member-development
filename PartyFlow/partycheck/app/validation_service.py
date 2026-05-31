"""
validation_service.py — 校验服务

调用规范化 → 规则校验 → 异常汇总 → 返回完整校验结果。
"""

import time
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

from core.normalizer import normalize_data, NormalizationResult
from core.rule_engine import run_validation
from core.issue_builder import IssueCollection, Issue
from core.metrics import calculate_metrics, ValidationMetrics
from app.import_service import ImportResult
from infra.logger import logger


@dataclass
class ValidationResult:
    """校验结果"""
    success: bool = True
    table_type: str = ""
    table_type_name: str = ""
    file_name: str = ""

    # 数据
    original_data: List[Dict[str, Any]] = field(default_factory=list)
    normalized_data: List[Dict[str, Any]] = field(default_factory=list)
    headers: List[str] = field(default_factory=list)

    # 异常
    issues: List[Issue] = field(default_factory=list)
    issue_collection: Optional[IssueCollection] = None

    # 统计
    total_count: int = 0
    normal_count: int = 0
    issue_count: int = 0
    critical_count: int = 0
    warning_count: int = 0
    info_count: int = 0
    normalization_fixes: int = 0
    metrics: Optional[ValidationMetrics] = None

    # 性能
    duration_ms: int = 0
    message: str = ""


class ValidationService:
    """校验服务"""

    def validate(self, import_result: ImportResult) -> ValidationResult:
        """
        对导入结果执行完整校验流程。

        Args:
            import_result: 导入结果

        Returns:
            ValidationResult
        """
        start_time = time.time()
        result = ValidationResult(
            table_type=import_result.table_type,
            table_type_name=import_result.table_type_name,
            file_name=import_result.file_name,
            original_data=import_result.data,
            headers=import_result.headers,
        )

        logger.info(f"开始校验: {import_result.table_type_name}, {len(import_result.data)} 条数据")

        # 1. 规范化
        norm_result = normalize_data(import_result.data)
        result.normalized_data = norm_result.data
        result.normalization_fixes = norm_result.field_fix_count

        logger.info(f"规范化完成: 修正 {norm_result.field_fix_count} 个字段")

        # 2. 规则校验
        issue_collection = run_validation(
            import_result.table_type,
            norm_result.data,
            import_result.table_type_name,
        )
        result.issue_collection = issue_collection
        result.issues = issue_collection.issues

        logger.info(f"规则校验完成: 发现 {len(issue_collection.issues)} 条异常")

        # 3. 统计
        metrics = calculate_metrics(
            len(import_result.data),
            issue_collection,
            norm_result.field_fix_count,
        )
        result.metrics = metrics
        result.total_count = metrics.total_count
        result.normal_count = metrics.normal_count
        result.issue_count = metrics.issue_count
        result.critical_count = metrics.critical_count
        result.warning_count = metrics.warning_count
        result.info_count = metrics.info_count

        # 4. 耗时
        elapsed = (time.time() - start_time) * 1000
        result.duration_ms = int(elapsed)
        result.message = f"校验完成，共处理 {result.total_count} 条，发现 {result.issue_count} 条异常"

        logger.info(f"校验耗时: {result.duration_ms}ms")

        return result
