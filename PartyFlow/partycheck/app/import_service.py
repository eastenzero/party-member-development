"""
import_service.py — 导入服务

接收文件路径 → 调用模板识别 → 读取 Excel → 返回结构化数据。
"""

import os
import shutil
from datetime import datetime
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field

from infra.excel.reader import auto_detect_and_read
from core.template_detector import detect_template, DetectionResult
from core.field_mapper import map_headers
from infra.logger import logger


@dataclass
class ImportResult:
    """导入结果"""
    success: bool = False
    file_path: str = ""
    file_name: str = ""
    table_type: str = ""  # activist / development / probationary
    table_type_name: str = ""  # 中文名
    record_count: int = 0
    data: List[Dict[str, Any]] = field(default_factory=list)
    headers: List[str] = field(default_factory=list)
    detection: Optional[DetectionResult] = None
    message: str = ""


class ImportService:
    """导入服务"""

    def import_file(self, file_path: str) -> ImportResult:
        """
        导入单个 Excel 文件。

        Args:
            file_path: Excel 文件路径

        Returns:
            ImportResult
        """
        result = ImportResult(file_path=file_path)
        result.file_name = os.path.basename(file_path)

        logger.info(f"开始导入文件: {result.file_name}")

        # 0. 自动备份原始文件
        try:
            self._backup_file(file_path)
        except Exception as e:
            logger.warning(f"备份失败（不影响导入）: {e}")

        # 1. 读取 Excel
        try:
            read_result = auto_detect_and_read(file_path)
        except PermissionError:
            result.message = f"文件已被其他程序占用，请关闭后重试: {result.file_name}"
            logger.error(result.message)
            return result
        except UnicodeDecodeError:
            result.message = f"文件编码异常，请确认是否为标准 Excel 文件: {result.file_name}"
            logger.error(result.message)
            return result
        except Exception as e:
            result.message = f"文件读取失败: {str(e)}"
            logger.error(result.message)
            return result

        if not read_result.success:
            result.message = read_result.message
            logger.error(f"读取失败: {read_result.message}")
            return result

        logger.info(f"读取成功: {len(read_result.data)} 行, 表头: {[h for h in read_result.headers if h]}")

        # 2. 字段映射
        mapped_headers, mapping_log, _ = map_headers(read_result.headers)
        if mapping_log:
            logger.info(f"字段映射: {mapping_log}")

        # 对数据也做字段映射
        mapped_data = []
        for row in read_result.data:
            new_row = {}
            for k, v in row.items():
                mapped_key = mapping_log.get(k, k) if k else k
                new_row[mapped_key] = v
            mapped_data.append(new_row)

        # 3. 模板识别
        detection = detect_template(
            read_result.title_text,
            mapped_headers,
            read_result.sub_headers
        )
        result.detection = detection

        if not detection.table_type:
            result.message = detection.message
            logger.warning(f"模板识别失败: {detection.message}")
            return result

        result.table_type = detection.table_type
        result.table_type_name = detection.table_name
        result.headers = mapped_headers
        result.data = mapped_data
        result.record_count = len(mapped_data)
        result.success = True
        result.message = detection.message

        logger.info(f"识别结果: {detection.table_name} (置信度: {detection.confidence:.0%})")
        logger.info(f"匹配字段: {len(detection.matched_fields)}, "
                    f"缺失字段: {len(detection.missing_fields)}, "
                    f"多余字段: {len(detection.extra_fields)}")

        return result

    @staticmethod
    def _backup_file(file_path: str):
        """自动备份原始文件"""
        backup_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data", "backups"
        )
        os.makedirs(backup_dir, exist_ok=True)

        filename = os.path.basename(file_path)
        name, ext = os.path.splitext(filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{name}_{timestamp}{ext}"
        backup_path = os.path.join(backup_dir, backup_name)

        shutil.copy2(file_path, backup_path)
        logger.info(f"已备份: {backup_path}")

