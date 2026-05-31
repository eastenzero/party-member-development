"""
sqlite_client.py — SQLite 连接管理

管理 partycheck.db 的创建和连接，初始化表结构。
"""

import sqlite3
import os
from typing import Optional


# 默认数据库路径
DEFAULT_DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data")
DEFAULT_DB_PATH = os.path.join(DEFAULT_DB_DIR, "partycheck.db")


class SQLiteClient:
    """SQLite 数据库客户端"""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or DEFAULT_DB_PATH
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def initialize(self):
        """初始化数据库表结构"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # 规则配置表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rule_code TEXT UNIQUE NOT NULL,
                rule_name TEXT NOT NULL,
                table_type TEXT NOT NULL,
                rule_type TEXT DEFAULT '',
                description TEXT DEFAULT '',
                threshold_value TEXT DEFAULT '',
                severity TEXT DEFAULT 'warning',
                message TEXT DEFAULT '',
                enabled INTEGER DEFAULT 1,
                stage INTEGER DEFAULT 0,
                stage_order INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 兼容升级：如果现有表中缺少 stage/stage_order 字段，就动态添加
        for col_name, col_def in [("stage", "INTEGER DEFAULT 0"), ("stage_order", "INTEGER DEFAULT 0")]:
            try:
                cursor.execute(f"ALTER TABLE rules ADD COLUMN {col_name} {col_def}")
            except Exception:
                pass  # 字段已存在，忽略

        # 任务日志表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS task_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                table_type TEXT DEFAULT '',
                table_type_name TEXT DEFAULT '',
                record_count INTEGER DEFAULT 0,
                issue_count INTEGER DEFAULT 0,
                critical_count INTEGER DEFAULT 0,
                warning_count INTEGER DEFAULT 0,
                info_count INTEGER DEFAULT 0,
                normalization_fixes INTEGER DEFAULT 0,
                export_count INTEGER DEFAULT 0,
                duration_ms INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 每日统计表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stat_date TEXT UNIQUE NOT NULL,
                processed_count INTEGER DEFAULT 0,
                issue_count INTEGER DEFAULT 0,
                export_count INTEGER DEFAULT 0,
                run_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 系统设置表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS app_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT UNIQUE NOT NULL,
                setting_value TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    def execute(self, sql: str, params: tuple = ()) -> list:
        """执行查询"""
        conn = self.get_connection()
        try:
            cursor = conn.execute(sql, params)
            if sql.strip().upper().startswith("SELECT"):
                return [dict(row) for row in cursor.fetchall()]
            conn.commit()
            return []
        finally:
            conn.close()

    def execute_insert(self, sql: str, params: tuple = ()) -> int:
        """执行插入，返回 lastrowid"""
        conn = self.get_connection()
        try:
            cursor = conn.execute(sql, params)
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()
