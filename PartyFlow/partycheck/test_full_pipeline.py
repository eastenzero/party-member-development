"""
生成测试数据并运行全流程测试
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import openpyxl
from openpyxl.styles import Font, Alignment
from datetime import datetime

def create_test_activist_file(path):
    """创建入党积极分子测试数据"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "积极分子"

    # 标题行
    ws.merge_cells('A1:N1')
    ws.cell(1, 1, "山东第一医科大学（山东省医学科学院）学生入党积极分子备案表")

    # 第2行
    ws.merge_cells('A2:N2')
    ws.cell(2, 1, "党委盖章                 党委书记签字：              填表时间：")

    # 表头
    headers = ["序号", "姓名", "性别", "出生年月日", "民族", "籍贯",
               "专业", "年级", "班级", "本科/硕士研究生/博士研究生",
               "职务", "入党申请书时间(年月日)", "确定为入党积极分子时间(年月日)", "党校培训成绩"]
    for i, h in enumerate(headers, 1):
        ws.cell(3, i, h)

    # 示例行
    ws.cell(4, 1, "示例")
    ws.cell(4, 2, "张三丰")

    # 测试数据 (从第5行开始)
    test_data = [
        [1, "王明", "男", datetime(2000, 5, 15), "汉", "山东济南", "临床医学", "2019", "1班", "本科", "班长",
         datetime(2018, 10, 8), datetime(2019, 5, 10), 85],
        [2, "李华", "女", datetime(2001, 8, 20), "汉", "山东青岛", "护理学", "2020", "2班", "本科", "",
         datetime(2020, 9, 15), datetime(2020, 10, 20), 90],  # 申请到积极分子只有1个月
        [3, "张伟", "男", datetime(2003, 11, 5), "回", "安徽合肥", "药学", "2021", "1班", "本科", "学习委员",
         datetime(2021, 3, 1), datetime(2021, 6, 15), 78],
        [4, " 赵六 ", "男", datetime(2002, 2, 14), "汉", "河北石家庄", "预防医学", "2020", "3班", "本科", "",
         datetime(2017, 9, 1), datetime(2018, 5, 20), 82],  # 16岁递交申请
        [5, "周芳", "女", None, "汉", "江苏南京", "中医学", "2019", "2班", "本科", "",
         datetime(2019, 10, 1), datetime(2020, 6, 1), "优秀"],  # 出生日期缺失，成绩非数字
        [6, "吴强", "男", datetime(2001, 7, 8), "苗", "贵州贵阳", "口腔医学", "2020", "1班", "硕士研究生", "",
         None, datetime(2021, 4, 10), 88],  # 入党申请书时间缺失
        [7, "陈静", "女", datetime(2000, 12, 25), "汉", "山东烟台", "影像学", "2019", "3班", "本科", "团支书",
         datetime(2019, 11, 20), datetime(2020, 8, 15), 92],
        [8, "刘洋", "男", datetime(2001, 3, 1), "满", "辽宁沈阳", "检验医学", "2020", "2班", "本科", "",
         datetime(2020, 10, 10), datetime(2021, 5, 20), 75],
    ]

    for row_idx, row_data in enumerate(test_data, 5):
        for col_idx, val in enumerate(row_data, 1):
            ws.cell(row_idx, col_idx, val)

    wb.save(path)
    wb.close()
    print(f"已创建: {path} ({len(test_data)} 条测试数据)")


def create_test_probationary_file(path):
    """创建预备党员测试数据"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "预备党员"

    ws.merge_cells('A1:O1')
    ws.cell(1, 1, "山东第一医科大学（山东省医学科学院）学生预备党员备案表")

    ws.merge_cells('A2:O2')
    ws.cell(2, 1, "党委(党总支)盖章                 党委(党总支)书记签字：")

    headers = ["序号", "姓名", "性别", "籍贯", "民族", "学历", "身份证号",
               "所属党支部", "入党申请书时间（年月日）", "确定为入党积极分子时间（年月日）",
               "确定为发展对象时间（年月日）", "入党时间（年月日）",
               "入党志愿书编号", "手机号码", "备注"]
    for i, h in enumerate(headers, 1):
        ws.cell(3, i, h)

    ws.cell(4, 1, "示例")

    test_data = [
        [1, "王明", "男", "山东济南", "汉", "高中", "370102200005150018",
         "临床医学第一党支部", datetime(2018, 10, 8), datetime(2019, 5, 10),
         datetime(2020, 6, 1), datetime(2020, 12, 15), "2020-SD-0001234", "13800138001", ""],
        [2, "李华", "女", "山东青岛", "汉", "高中", "370202200108200025",
         "护理学党支部", datetime(2019, 9, 15), datetime(2020, 4, 20),
         datetime(2020, 10, 1), datetime(2020, 11, 15), "2020-SD-0001235", "13900139002", ""],  # 发展对象到入党不足2个月
        [3, "张伟", "男", "安徽合肥", "回", "高中", "340100200311050011",
         "药学党支部", datetime(2021, 3, 1), datetime(2021, 9, 15),
         datetime(2022, 1, 1), datetime(2022, 4, 1), "2022-SD-0002345", "15000150003", ""],  # 积极分子到发展对象不足1年 (6个月)
        [4, "赵六", "男", "河北石家庄", "汉", "高中", "13010220020214001X",
         "预防医学党支部", datetime(2020, 9, 1), datetime(2021, 5, 20),
         datetime(2022, 6, 1), datetime(2022, 10, 15), "2022-SD-0003456", "18600186004", ""],
        [5, "周芳", "女", "江苏南京", "汉", "高中", "32010220001225001",
         "中医学党支部", datetime(2019, 10, 1), datetime(2020, 6, 1),
         datetime(2021, 7, 1), datetime(2021, 12, 20), "2021-SD-0004567", "13700137005", ""],  # 身份证只有17位
    ]

    for row_idx, row_data in enumerate(test_data, 5):
        for col_idx, val in enumerate(row_data, 1):
            ws.cell(row_idx, col_idx, val)

    wb.save(path)
    wb.close()
    print(f"已创建: {path} ({len(test_data)} 条测试数据)")


# 创建测试数据目录
test_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_data")
os.makedirs(test_dir, exist_ok=True)

activist_path = os.path.join(test_dir, "测试_入党积极分子备案表.xlsx")
probationary_path = os.path.join(test_dir, "测试_预备党员备案表.xlsx")

create_test_activist_file(activist_path)
create_test_probationary_file(probationary_path)

# 运行全流程测试
print("\n" + "=" * 60)
print("全流程测试")
print("=" * 60)

from app.import_service import ImportService
from app.validation_service import ValidationService
from app.export_service import ExportService
from app.stats_service import StatsService
from infra.db.sqlite_client import SQLiteClient

db = SQLiteClient()
db.initialize()

for test_file in [activist_path, probationary_path]:
    print(f"\n{'─' * 60}")
    print(f"测试文件: {os.path.basename(test_file)}")
    print(f"{'─' * 60}")

    # 1. 导入
    import_svc = ImportService()
    import_result = import_svc.import_file(test_file)
    print(f"✓ 导入成功: {import_result.table_type_name}")
    print(f"  数据行数: {import_result.record_count}")

    if not import_result.success:
        print(f"✗ 导入失败: {import_result.message}")
        continue

    # 2. 校验
    val_svc = ValidationService()
    val_result = val_svc.validate(import_result)
    print(f"✓ 校验完成:")
    print(f"  总人数: {val_result.total_count}")
    print(f"  正常: {val_result.normal_count}")
    print(f"  异常: {val_result.issue_count}")
    print(f"  严重错误: {val_result.critical_count}")
    print(f"  一般错误: {val_result.warning_count}")
    print(f"  风险提示: {val_result.info_count}")
    print(f"  规范化修正: {val_result.normalization_fixes}")

    # 3. 异常详情
    if val_result.issues:
        print(f"\n  异常详情:")
        for issue in val_result.issues:
            print(f"    [{issue.severity}] 行{issue.row_index} {issue.person_name} "
                  f"- {issue.field_name}: {issue.message}")

    # 4. 导出
    export_svc = ExportService()
    out_dir = os.path.join(test_dir, "output", os.path.splitext(os.path.basename(test_file))[0])
    export_result = export_svc.export_all(val_result, out_dir)
    print(f"\n✓ 导出:")
    for f in export_result.files:
        print(f"    → {os.path.basename(f)}")

    # 5. 拆分导出
    split_result = export_svc.export_split(val_result, out_dir, dimension="class")
    print(f"✓ 拆分导出: {split_result.message}")

    # 6. 记录统计
    stats_svc = StatsService(db)
    stats_svc.record_task(
        file_name=os.path.basename(test_file),
        table_type=val_result.table_type,
        table_type_name=val_result.table_type_name,
        record_count=val_result.total_count,
        issue_count=val_result.issue_count,
        critical_count=val_result.critical_count,
        warning_count=val_result.warning_count,
        info_count=val_result.info_count,
        normalization_fixes=val_result.normalization_fixes,
        export_count=len(export_result.files),
        duration_ms=val_result.duration_ms,
    )

print(f"\n{'=' * 60}")
print("统计数据:")
stats_svc = StatsService(db)
dashboard = stats_svc.get_dashboard_data()
print(f"  今日: {dashboard['today']}")
print(f"  累计: {dashboard['total']}")
print(f"\n全流程测试完成！ ✅")
