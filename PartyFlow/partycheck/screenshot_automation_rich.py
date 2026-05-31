import sys
import os
import time
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QTimer, QThread
from PySide6.QtGui import QPixmap

# 确保项目根目录在 sys.path 中
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from ui.main_window import MainWindow

def capture_widget(widget, filename):
    """捕捉并保存组件截图"""
    pixmap = widget.grab()
    os.makedirs("screenshots_rich", exist_ok=True)
    path = os.path.join("screenshots_rich", filename)
    pixmap.save(path, "PNG")
    print(f"Saved screenshot: {path}")
    return path

def run_automation():
    app = QApplication(sys.argv)
    app.setApplicationName("PartyCheckAutomationRich")
    
    window = MainWindow()
    window.show()
    
    app.processEvents()
    time.sleep(2)
    
    screenshots_taken = []
    
    test_files = [
        os.path.join(project_root, "test_data", "real_anonymized", "积极分子_上半年_50人.xlsx"),
        os.path.join(project_root, "test_data", "real_anonymized", "发展对象_50人.xlsx"),
        os.path.join(project_root, "test_data", "real_anonymized", "预备党员_2025_50人.xlsx"),
    ]

    def step_1_dashboard_initial():
        print("Page 0: Dashboard Initial")
        window._switch_page(0)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "01_dashboard_initial.png"))
        QTimer.singleShot(500, step_2_load_multiple_files)

    def step_2_load_multiple_files():
        print(f"Loading {len(test_files)} test files...")
        window._switch_page(1)
        app.processEvents()
        
        # 模拟选中多个文件
        window.import_page._on_files_selected(test_files)
        
        def wait_for_all_processed():
            results = window.import_page.get_all_results()
            if len(results) == len(test_files):
                print("All files processed.")
                app.processEvents()
                time.sleep(1)
                screenshots_taken.append(capture_widget(window, "02_import_completed_rich.png"))
                
                # 切换到校验结果页 (查看最后一个处理的)
                window.import_page._on_view_result()
                QTimer.singleShot(1000, step_3_validation_rich)
            else:
                print(f"Waiting for processing... ({len(results)}/{len(test_files)})")
                QTimer.singleShot(2000, wait_for_all_processed)
        
        wait_for_all_processed()

    def step_3_validation_rich():
        print("Page 2: Validation Result (Rich)")
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "03_validation_result_rich.png"))
        QTimer.singleShot(500, step_4_issues_rich)

    def step_4_issues_rich():
        print("Page 3: Issues List (Rich)")
        window._switch_page(3)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "04_issues_list_rich.png"))
        QTimer.singleShot(500, step_5_export_rich)

    def step_5_export_rich():
        print("Page 4: Export (Rich)")
        window._switch_page(4)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "05_export_page_rich.png"))
        QTimer.singleShot(500, step_6_dashboard_final)

    def step_6_dashboard_final():
        print("Page 0: Dashboard Final (With Data)")
        window._switch_page(0)
        app.processEvents()
        window.dashboard_page.refresh() # 确保刷新
        time.sleep(2)
        screenshots_taken.append(capture_widget(window, "06_dashboard_rich.png"))
        QTimer.singleShot(500, step_7_stats_rich)

    def step_7_stats_rich():
        print("Page 6: Stats Log (Rich)")
        window._switch_page(6)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "07_stats_log_rich.png"))
        QTimer.singleShot(500, finish)

    def finish():
        print("Rich automation finished.")
        print(f"Total rich screenshots: {len(screenshots_taken)}")
        app.quit()

    QTimer.singleShot(1000, step_1_dashboard_initial)
    sys.exit(app.exec())

if __name__ == "__main__":
    run_automation()
