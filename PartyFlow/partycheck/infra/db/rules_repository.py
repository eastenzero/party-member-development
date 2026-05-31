"""
rules_repository.py — 规则存储

规则配置的数据库存储和查询。
"""

from typing import List, Dict, Optional
from infra.db.sqlite_client import SQLiteClient


class RulesRepository:
    """规则仓库"""

    def __init__(self, db_client: Optional[SQLiteClient] = None):
        self.db = db_client or SQLiteClient()

    def get_all_rules(self) -> List[Dict]:
        """获取所有规则（按阶段和阶段内顺序排列）"""
        return self.db.execute(
            "SELECT * FROM rules ORDER BY stage ASC, stage_order ASC, table_type, rule_code"
        )

    def get_rules_by_type(self, table_type: str) -> List[Dict]:
        """获取指定表格类型的规则（按阶段顺序排列）"""
        return self.db.execute(
            "SELECT * FROM rules WHERE table_type = ? ORDER BY stage ASC, stage_order ASC, rule_code",
            (table_type,)
        )

    def get_enabled_rules(self, table_type: str) -> List[Dict]:
        """获取指定类型的已启用规则"""
        return self.db.execute(
            "SELECT * FROM rules WHERE table_type = ? AND enabled = 1 ORDER BY rule_code",
            (table_type,)
        )

    def upsert_rule(self, rule_data: Dict) -> int:
        """插入或更新规则"""
        existing = self.db.execute(
            "SELECT id FROM rules WHERE rule_code = ?",
            (rule_data["rule_code"],)
        )

        if existing:
            self.db.execute(
                """UPDATE rules SET
                    rule_name = ?, table_type = ?, description = ?,
                    severity = ?, enabled = ?,
                    stage = ?, stage_order = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE rule_code = ?""",
                (rule_data.get("rule_name", ""),
                 rule_data.get("table_type", ""),
                 rule_data.get("description", ""),
                 rule_data.get("severity", "warning"),
                 1 if rule_data.get("enabled", True) else 0,
                 rule_data.get("stage", 0),
                 rule_data.get("stage_order", 0),
                 rule_data["rule_code"])
            )
            return existing[0]["id"]
        else:
            return self.db.execute_insert(
                """INSERT INTO rules
                (rule_code, rule_name, table_type, description, severity, enabled, stage, stage_order)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (rule_data["rule_code"],
                 rule_data.get("rule_name", ""),
                 rule_data.get("table_type", ""),
                 rule_data.get("description", ""),
                 rule_data.get("severity", "warning"),
                 1 if rule_data.get("enabled", True) else 0,
                 rule_data.get("stage", 0),
                 rule_data.get("stage_order", 0))
            )

    def toggle_rule(self, rule_code: str, enabled: bool):
        """启用/禁用规则"""
        self.db.execute(
            "UPDATE rules SET enabled = ?, updated_at = CURRENT_TIMESTAMP WHERE rule_code = ?",
            (1 if enabled else 0, rule_code)
        )
