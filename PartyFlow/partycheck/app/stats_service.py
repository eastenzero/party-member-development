"""
stats_service.py — 统计服务

提供累计统计、趋势数据等。
"""

from typing import Dict, List, Optional
from infra.db.sqlite_client import SQLiteClient
from infra.db.log_repository import LogRepository
from infra.db.stats_repository import StatsRepository


class StatsService:
    """统计服务"""

    def __init__(self, db_client: Optional[SQLiteClient] = None):
        self.db = db_client or SQLiteClient()
        self.log_repo = LogRepository(self.db)
        self.stats_repo = StatsRepository(self.db)

    def record_task(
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
    ):
        """记录一次处理任务"""
        self.log_repo.save_task_log(
            file_name=file_name,
            table_type=table_type,
            table_type_name=table_type_name,
            record_count=record_count,
            issue_count=issue_count,
            critical_count=critical_count,
            warning_count=warning_count,
            info_count=info_count,
            normalization_fixes=normalization_fixes,
            export_count=export_count,
            duration_ms=duration_ms,
        )
        self.stats_repo.update_daily_stats(
            processed_count=record_count,
            issue_count=issue_count,
            export_count=export_count,
        )

    def get_dashboard_data(self) -> Dict:
        """获取仪表盘数据"""
        today = self.log_repo.get_today_stats()
        total = self.log_repo.get_total_stats()
        recent_logs = self.log_repo.get_recent_logs(10)
        daily_trend = self.stats_repo.get_daily_stats(30)
        table_type_dist = self.log_repo.get_table_type_distribution()

        return {
            "today": today,
            "total": total,
            "recent_logs": recent_logs,
            "daily_trend": daily_trend,
            "table_type_dist": table_type_dist,
        }
