"""
党务智检（PartyCheck）— 发展党员备案表智能处理系统
应用入口

P1: 基于 PySide6 的桌面 GUI 模式
"""

import sys
import os

# 确保项目根目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main_gui():
    """GUI 模式入口"""
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import Qt
    from ui.main_window import MainWindow

    # 高 DPI 支持
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"

    app = QApplication(sys.argv)
    app.setApplicationName("PartyCheck")
    app.setApplicationDisplayName("党务智检")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


def main_cli():
    """P0 命令行模式（保留向后兼容）"""
    from app.import_service import ImportService
    from app.validation_service import ValidationService
    from app.export_service import ExportService
    from infra.db.sqlite_client import SQLiteClient

    db = SQLiteClient()
    db.initialize()
    print("党务智检（PartyCheck）已启动")
    print("=" * 60)

    if len(sys.argv) < 3:
        print("用法: python main.py cli <Excel文件路径>")
        return

    file_path = sys.argv[2]
    if not os.path.exists(file_path):
        print(f"错误: 文件不存在 - {file_path}")
        return

    # 1. 导入
    import_svc = ImportService()
    result = import_svc.import_file(file_path)
    if not result.success:
        print(f"导入失败: {result.message}")
        return

    print(f"✓ 识别表格类型: {result.table_type}")
    print(f"✓ 数据行数: {result.record_count}")
    print()

    # 2. 校验
    validation_svc = ValidationService()
    val_result = validation_svc.validate(result)
    print(f"校验完成:")
    print(f"  - 总人数: {val_result.total_count}")
    print(f"  - 正常: {val_result.normal_count}")
    print(f"  - 异常: {val_result.issue_count}")
    print(f"  - 严重错误: {val_result.critical_count}")
    print(f"  - 一般错误: {val_result.warning_count}")
    print(f"  - 风险提示: {val_result.info_count}")
    print()

    # 3. 显示异常详情
    if val_result.issues:
        print("异常详情 (前 20 条):")
        print("-" * 60)
        for issue in val_result.issues[:20]:
            print(f"  [{issue.severity}] 行{issue.row_index} {issue.person_name} "
                  f"- {issue.field_name}: {issue.message}")
        if len(val_result.issues) > 20:
            print(f"  ... 还有 {len(val_result.issues) - 20} 条异常")
    print()

    # 4. 导出
    export_svc = ExportService()
    out_dir = os.path.join(os.path.dirname(file_path), "partycheck_output")
    export_result = export_svc.export_all(val_result, out_dir)
    print(f"导出完成: {export_result.message}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "cli":
        main_cli()
    else:
        main_gui()
