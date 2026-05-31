"""
stats_repository.py — 统计存储

每日统计汇总的存储和查询。
"""

from datetime import date
from typing import List, Dict, Optional
from infra.db.sqlite_client import SQLiteClient


class StatsRepository:
    """统计仓库"""

    def __init__(self, db_client: Optional[SQLiteClient] = None):
        self.db = db_client or SQLiteClient()

    def update_daily_stats(
        self,
        processed_count: int = 0,
        issue_count: int = 0,
        export_count: int = 0,
    ):
        """更新今日统计"""
        today = date.today().isoformat()

        existing = self.db.execute(
            "SELECT * FROM daily_stats WHERE stat_date = ?", (today,)
        )

        if existing:
            self.db.execute(
                """UPDATE daily_stats SET
                    processed_count = processed_count + ?,
                    issue_count = issue_count + ?,
                    export_count = export_count + ?,
                    run_count = run_count + 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE stat_date = ?""",
                (processed_count, issue_count, export_count, today)
            )
        else:
            self.db.execute_insert(
                """INSERT INTO daily_stats
                (stat_date, processed_count, issue_count, export_count, run_count)
                VALUES (?, ?, ?, ?, 1)""",
                (today, processed_count, issue_count, export_count)
            )

    def get_daily_stats(self, days: int = 30) -> List[Dict]:
        """获取最近 N 天的统计"""
        return self.db.execute(
            """SELECT * FROM daily_stats
            ORDER BY stat_date DESC LIMIT ?""",
            (days,)
        )
