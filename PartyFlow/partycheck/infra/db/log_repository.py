"""
log_repository.py — 日志存储

存储和查询任务处理日志。
"""

from datetime import datetime, date
from typing import List, Dict, Optional
from infra.db.sqlite_client import SQLiteClient


class LogRepository:
    """任务日志仓库"""

    def __init__(self, db_client: Optional[SQLiteClient] = None):
        self.db = db_client or SQLiteClient()

    def save_task_log(
        self,
        file_name: str,
        table_type: str = "",
        table_type_name: str = "",
        record_count: int = 0,
        issue_count: int = 0,
        critical_count: int = 0,
        warning_count: int = 0,
        info_count: int = 0,
        normalization_fixes: int = 0,
        export_count: int = 0,
        duration_ms: int = 0,
    ) -> int:
        """保存任务日志"""
        return self.db.execute_insert(
            """INSERT INTO task_logs
            (file_name, table_type, table_type_name, record_count,
             issue_count, critical_count, warning_count, info_count,
             normalization_fixes, export_count, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (file_name, table_type, table_type_name, record_count,
             issue_count, critical_count, warning_count, info_count,
             normalization_fixes, export_count, duration_ms)
        )

    def get_recent_logs(self, limit: int = 20) -> List[Dict]:
        """获取最近的任务日志"""
        return self.db.execute(
            "SELECT * FROM task_logs ORDER BY created_at DESC LIMIT ?",
            (limit,)
        )

    def get_today_stats(self) -> Dict:
        """获取今日统计"""
        today = date.today().isoformat()
        rows = self.db.execute(
            """SELECT
                COUNT(*) as run_count,
                COALESCE(SUM(record_count), 0) as processed_count,
                COALESCE(SUM(issue_count), 0) as issue_count,
                COALESCE(SUM(export_count), 0) as export_count
            FROM task_logs WHERE DATE(created_at) = ?""",
            (today,)
        )
        return rows[0] if rows else {"run_count": 0, "processed_count": 0, "issue_count": 0, "export_count": 0}

    def get_total_stats(self) -> Dict:
        """获取累计统计"""
        rows = self.db.execute(
            """SELECT
                COUNT(*) as total_runs,
                COALESCE(SUM(record_count), 0) as total_processed,
                COALESCE(SUM(issue_count), 0) as total_issues,
                COALESCE(SUM(export_count), 0) as total_exports,
                COALESCE(SUM(normalization_fixes), 0) as total_fixes
            FROM task_logs"""
        )
        return rows[0] if rows else {}

    def get_table_type_distribution(self) -> List[Dict]:
        """获取各表类型使用频次分布"""
        return self.db.execute(
            """SELECT table_type_name, COUNT(*) as count 
            FROM task_logs 
            WHERE table_type_name != '' 
            GROUP BY table_type_name 
            ORDER BY count DESC"""
        )

