"""
cli.py — 命令行入口

支持通过命令行完成导入、校验、导出全流程。

用法:
    python cli.py validate <文件路径> [--export <导出目录>]
    python cli.py stats
    python cli.py rules [--export <输出路径>]
"""

import argparse
import sys
import os
import json
import time

# 确保项目路径在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def cmd_validate(args):
    """执行校验流程"""
    from app.import_service import ImportService
    from app.validation_service import ValidationService
    from app.export_service import ExportService
    from app.stats_service import StatsService
    from infra.db.sqlite_client import SQLiteClient

    file_path = args.file
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return 1

    print(f"📥 正在导入: {os.path.basename(file_path)}")

    # 导入
    import_svc = ImportService()
    import_result = import_svc.import_file(file_path)
    if not import_result.success:
        print(f"❌ 导入失败: {import_result.message}")
        return 1

    print(f"✅ 识别为: {import_result.table_type_name}，共 {import_result.record_count} 条数据")

    # 校验
    print("🔍 正在规范化和校验...")
    val_svc = ValidationService()
    val_result = val_svc.validate(import_result)

    print(f"\n{'='*60}")
    print(f"📊 校验结果: {val_result.table_type_name}")
    print(f"{'='*60}")
    print(f"  总人数:    {val_result.total_count}")
    print(f"  正常:      {val_result.normal_count}")
    print(f"  异常:      {val_result.issue_count}")
    print(f"  严重错误:  {val_result.critical_count}")
    print(f"  一般错误:  {val_result.warning_count}")
    print(f"  风险提示:  {val_result.info_count}")
    print(f"  规范化修正: {val_result.normalization_fixes}")
    print(f"  耗时:      {val_result.duration_ms}ms")
    print(f"{'='*60}\n")

    # 显示异常详情
    if val_result.issues:
        print("⚠️ 异常详情:")
        for i, issue in enumerate(val_result.issues[:50], 1):
            severity_icon = {"严重错误": "🔴", "一般错误": "🟡", "风险提示": "🔵"}.get(issue.severity, "⚪")
            print(f"  {i}. {severity_icon} [{issue.severity}] 行{issue.row_index} {issue.person_name}")
            print(f"     字段: {issue.field_name}")
            print(f"     原因: {issue.message}")
            if issue.suggestion:
                print(f"     建议: {issue.suggestion}")
            print()
        if len(val_result.issues) > 50:
            print(f"  ... 还有 {len(val_result.issues) - 50} 条异常未显示")

    # 记录到数据库
    try:
        db = SQLiteClient()
        db.initialize()
        stats_svc = StatsService(db)
        stats_svc.record_task(
            file_name=val_result.file_name,
            table_type=val_result.table_type,
            table_type_name=val_result.table_type_name,
            record_count=val_result.total_count,
            issue_count=val_result.issue_count,
            critical_count=val_result.critical_count,
            warning_count=val_result.warning_count,
            info_count=val_result.info_count,
            normalization_fixes=val_result.normalization_fixes,
            duration_ms=val_result.duration_ms,
        )
    except Exception:
        pass

    # 导出
    if args.export:
        export_dir = args.export
        os.makedirs(export_dir, exist_ok=True)
        print(f"📤 正在导出到: {export_dir}")
        export_svc = ExportService()
        export_result = export_svc.export_all(val_result, export_dir)
        print(f"✅ {export_result.message}")

    return 0


def cmd_stats(args):
    """显示统计摘要"""
    from app.stats_service import StatsService
    from infra.db.sqlite_client import SQLiteClient

    db = SQLiteClient()
    db.initialize()
    stats_svc = StatsService(db)
    data = stats_svc.get_dashboard_data()

    today = data.get("today", {})
    total = data.get("total", {})

    print(f"\n{'='*50}")
    print("📈 党务智检 — 使用统计")
    print(f"{'='*50}")
    print(f"\n📅 今日数据:")
    print(f"  处理次数: {today.get('run_count', 0)}")
    print(f"  处理量:   {today.get('processed_count', 0)}")
    print(f"  异常数:   {today.get('issue_count', 0)}")
    print(f"\n🏆 累计数据:")
    print(f"  总处理次数: {total.get('total_runs', 0)}")
    print(f"  总处理量:   {total.get('total_processed', 0)}")
    print(f"  总异常数:   {total.get('total_issues', 0)}")
    print(f"  总导出数:   {total.get('total_exports', 0)}")

    recent = data.get("recent_logs", [])
    if recent:
        print(f"\n📜 最近 {min(len(recent), 5)} 条记录:")
        for log in recent[:5]:
            print(f"  {log.get('created_at', '')}  {log.get('file_name', '')}  "
                  f"[{log.get('table_type_name', '')}]  "
                  f"{log.get('record_count', 0)}条 / {log.get('issue_count', 0)}异常")

    print(f"\n{'='*50}")
    return 0


def cmd_rules(args):
    """查看/导出规则"""
    from core.rule_engine import load_rules

    rules = load_rules()
    if args.export:
        export_data = []
        for r in rules:
            export_data.append({
                "rule_code": r.rule_code,
                "rule_name": r.rule_name,
                "table_type": r.table_type,
                "description": r.description,
                "severity": r.severity,
                "enabled": r.enabled,
            })
        with open(args.export, "w", encoding="utf-8") as f:
            json.dump(export_data, f, ensure_ascii=False, indent=4)
        print(f"✅ 规则已导出到: {args.export}")
    else:
        TYPE_MAP = {
            "activist": "入党积极分子",
            "development": "发展对象",
            "probationary": "预备党员",
            "full_member": "预备党员转正",
        }
        print(f"\n{'='*70}")
        print("⚙️ 当前校验规则列表")
        print(f"{'='*70}")
        for r in rules:
            status = "✅" if r.enabled else "❌"
            sev = {"critical": "严重", "warning": "一般", "info": "提示"}.get(r.severity, r.severity)
            print(f"  {status} [{sev}] {r.rule_code:20s} {TYPE_MAP.get(r.table_type, r.table_type):10s} {r.rule_name}")
        print(f"\n共 {len(rules)} 条规则")
    return 0


def main():
    parser = argparse.ArgumentParser(
        prog="partycheck",
        description="党务智检 — 命令行工具",
        epilog="示例: python cli.py validate ./test.xlsx --export ./output",
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # validate
    p_validate = subparsers.add_parser("validate", help="导入并校验 Excel 备案表")
    p_validate.add_argument("file", help="Excel 文件路径")
    p_validate.add_argument("--export", help="导出目录路径（可选）", default=None)

    # stats
    subparsers.add_parser("stats", help="查看使用统计")

    # rules
    p_rules = subparsers.add_parser("rules", help="查看或导出规则")
    p_rules.add_argument("--export", help="导出规则 JSON 路径（可选）", default=None)

    args = parser.parse_args()

    if args.command == "validate":
        sys.exit(cmd_validate(args))
    elif args.command == "stats":
        sys.exit(cmd_stats(args))
    elif args.command == "rules":
        sys.exit(cmd_rules(args))
    else:
        parser.print_help()
        sys.exit(0)


if __name__ == "__main__":
    main()
