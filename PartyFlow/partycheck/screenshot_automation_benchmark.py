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
    os.makedirs("screenshots_benchmark", exist_ok=True)
    path = os.path.join("screenshots_benchmark", filename)
    pixmap.save(path, "PNG")
    print(f"Saved screenshot: {path}")
    return path

def run_automation():
    app = QApplication(sys.argv)
    app.setApplicationName("PartyCheckAutomationBenchmark")
    
    window = MainWindow()
    window.show()
    
    app.processEvents()
    time.sleep(2)
    
    screenshots_taken = []
    
    # 2880 对应的大文件
    benchmark_file = os.path.join(os.path.dirname(project_root), "实际数据", "2021年学生预备党员备案表（2880人）.xlsx")
    
    start_time = None
    end_time = None

    def step_1_dashboard_initial():
        print("Page 0: Dashboard Initial")
        window._switch_page(0)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "01_dashboard_initial.png"))
        QTimer.singleShot(500, step_2_load_benchmark_file)

    def step_2_load_benchmark_file():
        nonlocal start_time
        if not os.path.exists(benchmark_file):
            print(f"Benchmark file not found: {benchmark_file}")
            app.quit()
            return
            
        print(f"Loading benchmark file: {benchmark_file}")
        window._switch_page(1)
        app.processEvents()
        
        start_time = time.time()
        window.import_page._on_files_selected([benchmark_file])
        
        def wait_for_processed():
            nonlocal end_time
            results = window.import_page.get_all_results()
            if len(results) >= 1:
                end_time = time.time()
                duration = end_time - start_time
                print(f"Benchmark finished. Total duration: {duration:.2f} seconds.")
                
                # 记录时间到文本文件以后续读取
                with open("benchmark_result.txt", "w") as f:
                    f.write(f"Total records: 2880\n")
                    f.write(f"Total time: {duration:.2f} seconds\n")
                    f.write(f"Avg time per record: {(duration/2880)*1000:.2f} ms\n")

                app.processEvents()
                time.sleep(1)
                screenshots_taken.append(capture_widget(window, "02_import_completed_benchmark.png"))
                
                # 切换到校验结果页
                window.import_page._on_view_result()
                QTimer.singleShot(2000, step_3_validation_benchmark)
            else:
                print(f"Waiting for processing...")
                QTimer.singleShot(2000, wait_for_processed)
        
        wait_for_processed()

    def step_3_validation_benchmark():
        print("Page 2: Validation Result (Benchmark)")
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "03_validation_result_benchmark.png"))
        QTimer.singleShot(500, step_4_dashboard_final)

    def step_4_dashboard_final():
        print("Page 0: Dashboard Final (Benchmark Scale)")
        window._switch_page(0)
        app.processEvents()
        window.dashboard_page.refresh()
        time.sleep(2)
        screenshots_taken.append(capture_widget(window, "04_dashboard_benchmark.png"))
        QTimer.singleShot(500, step_5_stats)

    def step_5_stats():
        print("Page 6: Stats Log (Benchmark)")
        window._switch_page(6)
        app.processEvents()
        time.sleep(1)
        screenshots_taken.append(capture_widget(window, "05_stats_log_benchmark.png"))
        QTimer.singleShot(500, finish)

    def finish():
        print("Benchmark automation finished.")
        app.quit()

    QTimer.singleShot(1000, step_1_dashboard_initial)
    sys.exit(app.exec())

if __name__ == "__main__":
    run_automation()
