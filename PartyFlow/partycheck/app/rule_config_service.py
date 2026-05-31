"""
rule_config_service.py — 规则配置服务

提供规则的增删改查接口。
"""

import json
import os
from typing import List, Dict, Optional
from infra.db.sqlite_client import SQLiteClient
from infra.db.rules_repository import RulesRepository


CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "infra", "config")


class RuleConfigService:
    """规则配置服务"""

    def __init__(self, db_client: Optional[SQLiteClient] = None):
        self.db = db_client or SQLiteClient()
        self.repo = RulesRepository(self.db)

    def init_default_rules(self):
        """从 JSON 配置初始化默认规则到数据库"""
        config_path = os.path.join(CONFIG_DIR, "rules.json")
        with open(config_path, "r", encoding="utf-8") as f:
            rules_data = json.load(f)

        for rule in rules_data:
            self.repo.upsert_rule(rule)

    def get_all_rules(self) -> List[Dict]:
        """获取所有规则"""
        return self.repo.get_all_rules()

    def get_rules_by_type(self, table_type: str) -> List[Dict]:
        """获取指定类型的规则"""
        return self.repo.get_rules_by_type(table_type)

    def update_rule(self, rule_data: Dict) -> int:
        """更新规则"""
        return self.repo.upsert_rule(rule_data)

    def toggle_rule(self, rule_code: str, enabled: bool):
        """启用/禁用规则"""
        self.repo.toggle_rule(rule_code, enabled)

    def reset_to_defaults(self):
        """重置为默认规则"""
        self.init_default_rules()
