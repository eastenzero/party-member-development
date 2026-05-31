import sys
import os
import time
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QTimer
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
    app.setApplicationName("PartyCheckAutomationMissing")
    
    window = MainWindow()
    window.show()
    window.resize(1200, 800)
    
    app.processEvents()
    time.sleep(2)
    
    screenshots_taken = []
    
    test_file = os.path.join(project_root, "test_data", "real_anonymized", "积极分子_上半年_50人.xlsx")

    def step_1_load_data():
        print(f"Loading test file: {test_file}")
        window._switch_page(1) # Import Page
        app.processEvents()
        window.import_page._on_files_selected([test_file])
        
        def wait_for_processed():
            results = window.import_page.get_all_results()
            if len(results) >= 1:
                print("File processed.")
                app.processEvents()
                time.sleep(1)
                # 切换到导出页
                window._switch_page(4) 
                QTimer.singleShot(1000, step_2_export_options)
            else:
                QTimer.singleShot(1000, wait_for_processed)
        
        wait_for_processed()

    def step_2_export_options():
        print("Page 4: Export Options (Missing)")
        app.processEvents()
        # 设置导出目录为项目根目录下的 partycheck_output
        out_dir = os.path.join(project_root, "partycheck_output")
        os.makedirs(out_dir, exist_ok=True)
        window.export_page.dir_input.setText(out_dir)
        
        # 1. 截图显示下拉框选项
        window.export_page.dim_combo.showPopup()
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "08_export_split_options.png"))
        window.export_page.dim_combo.hidePopup()
        
        # 2. 点击执行拆分
        print("Executing split export...")
        window.export_page._execute_split()
        
        def wait_for_export():
            if window.export_page.result_frame.isVisible():
                print("Export completed.")
                app.processEvents()
                time.sleep(1)
                screenshots_taken.append(capture_widget(window, "09_export_result_tree.png"))
                QTimer.singleShot(500, finish)
            else:
                QTimer.singleShot(1000, wait_for_export)
        
        wait_for_export()

    def finish():
        print("Missing screenshots automation finished.")
        print(f"Total screenshots: {len(screenshots_taken)}")
        app.quit()

    QTimer.singleShot(1000, step_1_load_data)
    sys.exit(app.exec())

if __name__ == "__main__":
    run_automation()
