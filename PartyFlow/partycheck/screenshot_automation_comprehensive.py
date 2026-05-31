"""
screenshot_automation_comprehensive.py — 全面截图自动化

覆盖所有关键页面和对话框，使用真实数据填充以获得最佳视觉效果。
"""
import sys
import os
import time
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from ui.main_window import MainWindow

SCREENSHOT_DIR = "screenshots_rich"


def capture_widget(widget, filename):
    pixmap = widget.grab()
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    path = os.path.join(SCREENSHOT_DIR, filename)
    pixmap.save(path, "PNG")
    print(f"  -> Saved: {path}")
    return path


def run_automation():
    app = QApplication(sys.argv)
    app.setApplicationName("PartyCheckComprehensive")

    window = MainWindow()
    window.show()
    app.processEvents()
    time.sleep(2)

    screenshots = []

    # 使用真实大数据（有异常）
    real_file = os.path.join(
        os.path.dirname(project_root),
        "实际数据",
        "2021年学生预备党员备案表（2880人）.xlsx",
    )
    # 辅助匿名数据
    anon_files = [
        os.path.join(project_root, "test_data", "real_anonymized", "积极分子_上半年_50人.xlsx"),
        os.path.join(project_root, "test_data", "real_anonymized", "发展对象_50人.xlsx"),
    ]

    def step_01_dashboard_initial():
        """首页仪表盘（初始空态）"""
        print("[01] Dashboard initial")
        window._switch_page(0)
        app.processEvents()
        time.sleep(1)
        screenshots.append(capture_widget(window, "01_dashboard_initial.png"))
        QTimer.singleShot(300, step_02_import_empty)

    def step_02_import_empty():
        """导入页空态"""
        print("[02] Import page empty")
        window._switch_page(1)
        app.processEvents()
        time.sleep(1)
        screenshots.append(capture_widget(window, "02_import_page_empty.png"))
        QTimer.singleShot(300, step_03_load_real_data)

    def step_03_load_real_data():
        """加载真实大数据文件"""
        print("[03] Loading real data file...")
        if not os.path.exists(real_file):
            print(f"  Real file not found: {real_file}, skipping")
            QTimer.singleShot(300, step_10_load_anon_multi)
            return
        window._switch_page(1)
        app.processEvents()
        window.import_page._on_files_selected([real_file])

        def wait_real():
            results = window.import_page.get_all_results()
            if len(results) >= 1:
                print("  Real data processed.")
                app.processEvents()
                time.sleep(1)
                screenshots.append(capture_widget(window, "03_import_completed_real.png"))
                # 切换到校验结果页
                window.import_page._on_view_result()
                QTimer.singleShot(1500, step_04_validation_overview)
            else:
                QTimer.singleShot(2000, wait_real)

        QTimer.singleShot(2000, wait_real)

    def step_04_validation_overview():
        """校验结果总览（有异常数据）"""
        print("[04] Validation result overview")
        app.processEvents()
        time.sleep(1)
        screenshots.append(capture_widget(window, "03_validation_result_rich.png"))
        QTimer.singleShot(300, step_05_validation_row_select)

    def step_05_validation_row_select():
        """校验结果 - 选中有异常的行查看详情"""
        print("[05] Validation - selecting row with issues")
        vp = window.validation_page
        if vp._val_result and vp._val_result.issues:
            # 找到第一个有异常的行
            first_issue = vp._val_result.issues[0]
            issue_row = getattr(first_issue, "row_index", 1) - 1
            if issue_row < 0:
                issue_row = 0
            # 模拟点击该行
            vp.table.selectRow(issue_row)
            vp._on_row_clicked(issue_row)
            app.processEvents()
            time.sleep(0.5)
            screenshots.append(capture_widget(window, "04_validation_detail_rich.png"))
        QTimer.singleShot(300, step_06_member_stage_panel)

    def step_06_member_stage_panel():
        """查看发展阶段对话框"""
        print("[06] Member stage panel dialog")
        vp = window.validation_page
        if hasattr(vp, "_selected_row_data") and vp._selected_row_data:
            from ui.widgets.member_stage_panel import MemberStagePanelDialog

            issues_dicts = []
            if hasattr(vp, "_selected_row_issues"):
                for issue in vp._selected_row_issues:
                    issues_dicts.append({
                        "rule_code": getattr(issue, "rule_code", ""),
                        "field_name": getattr(issue, "field_name", ""),
                        "severity": getattr(issue, "severity", ""),
                        "message": getattr(issue, "message", ""),
                    })

            dlg = MemberStagePanelDialog(vp._selected_row_data, issues_dicts, parent=window)
            dlg.show()
            app.processEvents()
            time.sleep(1)
            screenshots.append(capture_widget(dlg, "09_member_stage_panel.png"))
            dlg.close()
        else:
            print("  No row selected, skipping member stage panel")
        QTimer.singleShot(300, step_07_fix_preview)

    def step_07_fix_preview():
        """一键修正预览对话框"""
        print("[07] Fix preview dialog")
        vp = window.validation_page
        if vp._val_result:
            from core.normalizer import clean_text, full_to_half
            from ui.widgets.fix_preview_dialog import FixPreviewDialog

            fix_items = []
            for r, row in enumerate(vp._val_result.original_data[:200]):
                row_index = r + 1
                person_name = str(row.get("姓名", "")).strip() or f"行{row_index}"
                for field_name, value in row.items():
                    if field_name.startswith("_") or value is None:
                        continue
                    original_str = str(value).strip() if value else ""
                    if not original_str:
                        continue
                    if isinstance(value, str) and (value != value.strip() or "  " in value):
                        fixed = clean_text(value)
                        if fixed and fixed != original_str:
                            fix_items.append({
                                "row_index": row_index,
                                "person_name": person_name,
                                "field_name": field_name,
                                "original_value": value,
                                "fixed_value": fixed,
                                "fix_type": "去除多余空格",
                            })
                            continue
                    if isinstance(value, str):
                        half = full_to_half(value)
                        if half != value:
                            fix_items.append({
                                "row_index": row_index,
                                "person_name": person_name,
                                "field_name": field_name,
                                "original_value": value,
                                "fixed_value": half.strip(),
                                "fix_type": "全角转半角",
                            })

            if fix_items:
                dialog = FixPreviewDialog(fix_items[:30], window)
                dialog.show()
                app.processEvents()
                time.sleep(1)
                screenshots.append(capture_widget(dialog, "10_fix_preview_dialog.png"))
                dialog.close()
            else:
                print("  No fixable items found")
        QTimer.singleShot(300, step_08_issues_page)

    def step_08_issues_page():
        """问题清单页面（有数据）"""
        print("[08] Issues page with data")
        window._switch_page(3)
        app.processEvents()
        time.sleep(1)
        screenshots.append(capture_widget(window, "04_issues_list_rich.png"))
        QTimer.singleShot(300, step_09_export_page)

    def step_09_export_page():
        """导出页面"""
        print("[09] Export page")
        window._switch_page(4)
        app.processEvents()
        time.sleep(1)
        screenshots.append(capture_widget(window, "05_export_page_rich.png"))
        QTimer.singleShot(300, step_10_load_anon_multi)

    def step_10_load_anon_multi():
        """加载多个匿名文件（展示多文件导入能力）"""
        print("[10] Loading multiple anonymized files...")
        window._switch_page(1)
        app.processEvents()
        existing = [f for f in anon_files if os.path.exists(f)]
        if existing:
            window.import_page._on_files_selected(existing)
            retries = [0]

            def wait_anon():
                retries[0] += 1
                app.processEvents()
                if retries[0] > 8:
                    print("  Timeout waiting for anon files, continuing...")
                    screenshots.append(capture_widget(window, "02_import_completed_rich.png"))
                    QTimer.singleShot(300, step_11_rules)
                    return
                results = window.import_page.get_all_results()
                if len(results) >= 3:
                    print(f"  Anonymized files processed ({len(results)} results).")
                    app.processEvents()
                    time.sleep(1)
                    screenshots.append(capture_widget(window, "02_import_completed_rich.png"))
                    QTimer.singleShot(500, step_11_rules)
                else:
                    print(f"  Waiting... ({len(results)} results so far)")
                    QTimer.singleShot(2000, wait_anon)

            QTimer.singleShot(2000, wait_anon)
        else:
            QTimer.singleShot(300, step_11_rules)

    def step_11_rules():
        """规则配置页面"""
        print("[11] Rules config page")
        window._switch_page(5)
        app.processEvents()
        time.sleep(1)
        screenshots.append(capture_widget(window, "11_rules_config.png"))
        QTimer.singleShot(300, step_12_dashboard_after)

    def step_12_dashboard_after():
        """任务执行后的仪表盘"""
        print("[12] Dashboard after processing")
        window._switch_page(0)
        app.processEvents()
        window.dashboard_page.refresh()
        time.sleep(2)
        screenshots.append(capture_widget(window, "06_dashboard_rich.png"))
        QTimer.singleShot(300, step_13_stats)

    def step_13_stats():
        """统计日志页面"""
        print("[13] Stats log page")
        window._switch_page(6)
        app.processEvents()
        time.sleep(1)
        screenshots.append(capture_widget(window, "07_stats_log_rich.png"))
        QTimer.singleShot(300, finish)

    def finish():
        print(f"\nComprehensive automation finished. Total screenshots: {len(screenshots)}")
        for s in screenshots:
            print(f"  {s}")
        app.quit()

    QTimer.singleShot(1000, step_01_dashboard_initial)
    sys.exit(app.exec())


if __name__ == "__main__":
    run_automation()
