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
    os.makedirs("screenshots", exist_ok=True)
    path = os.path.join("screenshots", filename)
    pixmap.save(path, "PNG")
    print(f"Saved screenshot: {path}")
    return path

def run_automation():
    app = QApplication(sys.argv)
    app.setApplicationName("PartyCheckAutomation")
    
    window = MainWindow()
    window.show()
    
    # 强制渲染
    app.processEvents()
    time.sleep(2)
    
    screenshots_taken = []
    
    def step_1_dashboard():
        print("Page 0: Dashboard")
        window._switch_page(0)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "01_dashboard.png"))
        QTimer.singleShot(500, step_2_import_empty)

    def step_2_import_empty():
        print("Page 1: Import Empty")
        window._switch_page(1)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "02_import_page_empty.png"))
        QTimer.singleShot(500, step_3_load_file)

    def step_3_load_file():
        # 模拟加载文件
        test_file = os.path.join(os.path.dirname(project_root), "学生入党积极分子备案表(校验）.xlsx")
        if not os.path.exists(test_file):
            print(f"Test file not found: {test_file}")
            QTimer.singleShot(500, step_4_rules)
            return
            
        print(f"Loading test file: {test_file}")
        window.import_page._on_files_selected([test_file])
        
        # 等待处理完成
        def check_processing():
            if window.import_page.get_last_result() is not None:
                print("Processing finished. Triggering view result...")
                window.import_page._on_view_result()
                app.processEvents()
                time.sleep(2) # 等待页面切换
                screenshots_taken.append(capture_widget(window, "03_validation_result.png"))
                QTimer.singleShot(500, step_4_rules)
            else:
                print("Waiting for processing...")
                QTimer.singleShot(1000, check_processing)
        
        check_processing()

    def step_4_rules():
        print("Page 5: Rules")
        window._switch_page(5)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "04_rules_config.png"))
        QTimer.singleShot(500, step_5_issues)

    def step_5_issues():
        print("Page 3: Issues")
        window._switch_page(3)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "05_issues_list.png"))
        QTimer.singleShot(500, step_6_export)

    def step_6_export():
        print("Page 4: Export")
        window._switch_page(4)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "06_export_page.png"))
        QTimer.singleShot(500, step_7_stats)

    def step_7_stats():
        print("Page 6: Stats")
        window._switch_page(6)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "07_stats_log.png"))
        QTimer.singleShot(500, finish)

    def finish():
        print("Automation finished.")
        print(f"Total screenshots: {len(screenshots_taken)}")
        app.quit()

    QTimer.singleShot(1000, step_1_dashboard)
    sys.exit(app.exec())

if __name__ == "__main__":
    run_automation()
