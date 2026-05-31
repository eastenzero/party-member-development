"""
anonymize_data.py — 实际数据去隐私化脚本

读取 实际数据/ 目录下所有 Excel 文件，替换敏感字段（姓名、身份证号、手机号、籍贯、
入党志愿书编号），保留表格结构和日期/数值逻辑，每文件抽取前 50 行数据行。
输出到 partycheck/test_data/real_anonymized/ 目录。
"""

import os
import random
import copy
import openpyxl
from openpyxl.utils import get_column_letter
from datetime import date, datetime

random.seed(42)

# ============================================================
# 假数据池
# ============================================================

SURNAMES = [
    "赵", "钱", "孙", "李", "周", "吴", "郑", "王", "冯", "陈",
    "褚", "卫", "蒋", "沈", "韩", "杨", "朱", "秦", "尤", "许",
    "何", "吕", "施", "张", "孔", "曹", "严", "华", "金", "魏",
    "陶", "姜", "戚", "谢", "邹", "苏", "潘", "葛", "范", "彭",
    "鲁", "马", "方", "任", "袁", "柳", "唐", "罗", "薛", "贺",
    "倪", "汤", "滕", "殷", "高", "夏", "蔡", "田", "樊", "胡",
    "凌", "霍", "程", "傅", "宋", "毛", "庞", "熊", "纪", "舒",
    "屈", "项", "祝", "董", "梁", "杜", "阮", "蓝", "闵", "席",
]

MALE_NAMES = [
    "伟", "强", "磊", "军", "勇", "杰", "涛", "明", "辉", "鹏",
    "浩", "宇", "博", "飞", "翔", "晨", "旭", "嘉", "睿", "哲",
    "泽", "昊", "天", "恒", "志", "文", "武", "刚", "毅", "峰",
    "阳", "俊", "建", "国", "成", "东", "海", "林", "松", "然",
    "子轩", "浩然", "博文", "天翔", "志远", "明哲", "子豪", "一鸣",
]

FEMALE_NAMES = [
    "芳", "娜", "静", "敏", "丽", "婷", "莉", "燕", "玲", "萍",
    "雪", "琴", "霞", "梅", "倩", "颖", "洁", "蕾", "璐", "薇",
    "雅", "欣", "悦", "晴", "琳", "思", "梦", "瑶", "慧", "佳",
    "诗涵", "雨萱", "欣怡", "梓涵", "雅琪", "思琪", "若曦", "佳怡",
]

PROVINCES_CITIES = [
    "河北石家庄", "河北唐山", "河北保定", "河北邯郸", "河北沧州",
    "河南郑州", "河南洛阳", "河南开封", "河南南阳", "河南信阳",
    "江苏南京", "江苏苏州", "江苏无锡", "江苏常州", "江苏徐州",
    "浙江杭州", "浙江宁波", "浙江温州", "浙江绍兴", "浙江嘉兴",
    "安徽合肥", "安徽芜湖", "安徽蚌埠", "安徽阜阳", "安徽淮南",
    "湖北武汉", "湖北宜昌", "湖北襄阳", "湖北荆州", "湖北黄石",
    "湖南长沙", "湖南株洲", "湖南衡阳", "湖南岳阳", "湖南常德",
    "四川成都", "四川绵阳", "四川德阳", "四川南充", "四川宜宾",
    "陕西西安", "陕西咸阳", "陕西宝鸡", "陕西渭南", "陕西延安",
    "辽宁沈阳", "辽宁大连", "辽宁鞍山", "辽宁锦州", "辽宁抚顺",
    "吉林长春", "吉林吉林", "吉林四平", "黑龙江哈尔滨", "黑龙江大庆",
    "山东济南", "山东青岛", "山东烟台", "山东潍坊", "山东临沂",
    "山东济宁", "山东泰安", "山东威海", "山东德州", "山东聊城",
    "广东广州", "广东深圳", "广东东莞", "广东佛山", "广东珠海",
    "福建福州", "福建厦门", "福建泉州", "江西南昌", "江西赣州",
]

# 合法手机号前缀 (运营商号段)
PHONE_PREFIXES = [
    "130", "131", "132", "133", "134", "135", "136", "137", "138", "139",
    "150", "151", "152", "153", "155", "156", "157", "158", "159",
    "170", "171", "172", "173", "175", "176", "177", "178",
    "180", "181", "182", "183", "184", "185", "186", "187", "188", "189",
]

# 虚构地区码 (用于身份证前6位)
AREA_CODES = [
    "110101", "110105", "120101", "130102", "140105", "150102",
    "210102", "220103", "230102", "310104", "320102", "330102",
    "340102", "350102", "360102", "370102", "410102", "420102",
    "430102", "440103", "450102", "460102", "500103", "510104",
    "520102", "530102", "540102", "610102", "620102", "630102",
    "640102", "650102", "370202", "370302", "370602", "370902",
]


# ============================================================
# 工具函数
# ============================================================

def calc_id_check_digit(id17: str) -> str:
    """计算身份证校验位"""
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_chars = "10X98765432"
    total = sum(int(id17[i]) * weights[i] for i in range(17))
    return check_chars[total % 11]


def generate_fake_id(birth_date, gender_str: str) -> str:
    """
    根据出生日期和性别生成合法虚构身份证号。
    birth_date: date 对象或 datetime 对象或包含日期的字符串
    gender_str: '男' 或 '女'
    """
    # 解析出生日期
    if isinstance(birth_date, datetime):
        bd = birth_date.date() if hasattr(birth_date, 'date') else birth_date
    elif isinstance(birth_date, date):
        bd = birth_date
    else:
        # 尝试从字符串解析
        s = str(birth_date).strip().replace('/', '-').replace('.', '-')
        try:
            bd = datetime.strptime(s[:10], "%Y-%m-%d").date()
        except ValueError:
            # 无法解析，用默认日期
            bd = date(2000, 1, 1)

    area = random.choice(AREA_CODES)
    date_part = bd.strftime("%Y%m%d")

    # 顺序码：奇数为男，偶数为女
    if gender_str == "男":
        seq = random.choice(range(1, 998, 2))  # 奇数
    else:
        seq = random.choice(range(2, 999, 2))  # 偶数

    id17 = f"{area}{date_part}{seq:03d}"
    check = calc_id_check_digit(id17)
    return f"{id17}{check}"


def generate_fake_phone() -> str:
    """生成合法格式的虚构手机号"""
    prefix = random.choice(PHONE_PREFIXES)
    suffix = "".join([str(random.randint(0, 9)) for _ in range(8)])
    return f"{prefix}{suffix}"


def generate_fake_name(gender_str: str) -> str:
    """根据性别生成随机中文姓名"""
    surname = random.choice(SURNAMES)
    if gender_str == "男":
        given = random.choice(MALE_NAMES)
    else:
        given = random.choice(FEMALE_NAMES)
    return f"{surname}{given}"


def anonymize_volunteer_id(vol_id: str) -> str:
    """匿名化入党志愿书编号，保留年份前缀，替换后6位"""
    if not vol_id or len(str(vol_id).strip()) < 6:
        return vol_id
    s = str(vol_id).strip()
    # 保留前面部分，替换最后6位为随机数字
    prefix = s[:-6]
    suffix = "".join([str(random.randint(0, 9)) for _ in range(6)])
    return f"{prefix}{suffix}"


# ============================================================
# 主逻辑：识别表格类型并处理
# ============================================================

# 敏感字段列名映射 (各字段可能出现的列名)
NAME_COLS = {"姓名"}
ID_COLS = {"身份证号"}
PHONE_COLS = {"手机号码"}
ORIGIN_COLS = {"籍贯"}
VOLUNTEER_ID_COLS = {"入党志愿书编号"}
BIRTH_COLS = {"出生年月日", "出生日期"}
GENDER_COLS = {"性别"}


def is_data_row(row_values):
    """判断是否为数据行（而非标题/表头/分区标记行）"""
    non_empty = sum(1 for v in row_values if v is not None and str(v).strip() != "")
    if non_empty < 3:
        return False
    # 检查第一个非空值是否为序号（数字）
    first_val = row_values[0]
    if first_val is not None:
        try:
            int(float(str(first_val)))
            return True
        except (ValueError, TypeError):
            pass
    return False


def find_header_row(ws, max_scan=6):
    """找到表头行（字段名最多的行）"""
    best_row = 1
    best_count = 0
    for row_idx in range(1, min(max_scan + 1, ws.max_row + 1)):
        vals = [ws.cell(row=row_idx, column=c).value for c in range(1, ws.max_column + 1)]
        non_empty_text = sum(1 for v in vals if v is not None and len(str(v).strip()) > 1)
        if non_empty_text > best_count:
            best_count = non_empty_text
            best_row = row_idx
    return best_row


def get_col_mapping(ws, header_row):
    """获取列名到列号的映射"""
    mapping = {}
    for col_idx in range(1, ws.max_column + 1):
        val = ws.cell(row=header_row, column=col_idx).value
        if val is not None:
            mapping[str(val).strip()] = col_idx
    return mapping


def process_file(input_path, output_path, max_data_rows=50):
    """处理单个文件的匿名化"""
    print(f"\n处理: {os.path.basename(input_path)}")

    wb = openpyxl.load_workbook(input_path)
    ws = wb.active

    # 找到表头行
    header_row = find_header_row(ws)
    col_map = get_col_mapping(ws, header_row)
    print(f"  表头行: {header_row}, 列数: {len(col_map)}")
    print(f"  列名: {list(col_map.keys())}")

    # 检查是否有子表头（发展对象表 row 4 有票数子列）
    sub_header_row = None
    if header_row == 3:
        row4_vals = [ws.cell(row=4, column=c).value for c in range(1, ws.max_column + 1)]
        non_empty_row4 = [v for v in row4_vals if v is not None and str(v).strip()]
        if non_empty_row4 and any(k in str(v) for v in non_empty_row4 for k in ["票", "人数", "党员"]):
            sub_header_row = 4
            # 把子表头的列名也加入映射
            for col_idx in range(1, ws.max_column + 1):
                val = ws.cell(row=4, column=col_idx).value
                if val is not None and str(val).strip():
                    key = str(val).strip()
                    if key not in col_map:
                        col_map[key] = col_idx
            print(f"  子表头行: {sub_header_row}, 补充列: {[str(ws.cell(row=4, column=c).value).strip() for c in range(1, ws.max_column+1) if ws.cell(row=4, column=c).value]}")

    # 确定敏感列的列号
    name_col = None
    id_col = None
    phone_col = None
    origin_col = None
    vol_id_col = None
    birth_col = None
    gender_col = None

    for col_name, col_idx in col_map.items():
        cn = col_name.strip()
        if cn in NAME_COLS:
            name_col = col_idx
        elif cn in ID_COLS:
            id_col = col_idx
        elif cn in PHONE_COLS:
            phone_col = col_idx
        elif cn in ORIGIN_COLS:
            origin_col = col_idx
        elif cn in VOLUNTEER_ID_COLS:
            vol_id_col = col_idx
        elif cn in BIRTH_COLS:
            birth_col = col_idx
        elif cn in GENDER_COLS:
            gender_col = col_idx

    print(f"  敏感列: 姓名={name_col}, 身份证={id_col}, 手机={phone_col}, 籍贯={origin_col}, 志愿书编号={vol_id_col}")
    print(f"  辅助列: 出生日期={birth_col}, 性别={gender_col}")

    # 姓名全局映射（同一原始姓名映射到同一假名）
    name_map = {}

    # 确定数据起始行
    data_start = header_row + 1
    if sub_header_row:
        data_start = sub_header_row + 1

    # 遍历数据行并计数
    data_row_count = 0
    rows_to_keep = set()  # 要保留的行号
    non_data_rows = set()  # 非数据行（分区标记等）

    # 先标记所有标题/表头行
    for r in range(1, data_start + 1):
        rows_to_keep.add(r)

    # 扫描数据行
    for row_idx in range(data_start, ws.max_row + 1):
        row_vals = [ws.cell(row=row_idx, column=c).value for c in range(1, ws.max_column + 1)]

        if is_data_row(row_vals):
            data_row_count += 1
            if data_row_count <= max_data_rows:
                rows_to_keep.add(row_idx)
        else:
            # 非数据行（分区标记如"上半年"、"下半年"）
            non_empty = sum(1 for v in row_vals if v is not None and str(v).strip())
            if non_empty > 0 and data_row_count < max_data_rows:
                rows_to_keep.add(row_idx)
                non_data_rows.add(row_idx)

    print(f"  原始数据行: {data_row_count}, 保留: {min(data_row_count, max_data_rows)}")

    # 创建新工作簿
    wb_new = openpyxl.Workbook()
    ws_new = wb_new.active
    ws_new.title = ws.title

    # 复制保留行（按原始顺序）
    new_row_idx = 1
    for orig_row in sorted(rows_to_keep):
        for col_idx in range(1, ws.max_column + 1):
            src_cell = ws.cell(row=orig_row, column=col_idx)
            dst_cell = ws_new.cell(row=new_row_idx, column=col_idx)
            dst_cell.value = src_cell.value

            # 复制基本样式
            if src_cell.font:
                dst_cell.font = copy.copy(src_cell.font)
            if src_cell.alignment:
                dst_cell.alignment = copy.copy(src_cell.alignment)

        # 如果是数据行，进行匿名化
        if orig_row >= data_start and orig_row not in non_data_rows:
            row_vals = [ws.cell(row=orig_row, column=c).value for c in range(1, ws.max_column + 1)]
            if is_data_row(row_vals):
                # 获取性别
                gender = "男"
                if gender_col:
                    g = ws.cell(row=orig_row, column=gender_col).value
                    if g and "女" in str(g):
                        gender = "女"

                # 获取出生日期（用于生成身份证）
                birth = None
                if birth_col:
                    birth = ws.cell(row=orig_row, column=birth_col).value
                elif id_col:
                    # 从原身份证号提取出生日期
                    orig_id = ws.cell(row=orig_row, column=id_col).value
                    if orig_id and len(str(orig_id).strip()) >= 14:
                        try:
                            id_str = str(orig_id).strip()
                            birth = datetime.strptime(id_str[6:14], "%Y%m%d").date()
                        except ValueError:
                            pass

                # 替换姓名
                if name_col:
                    orig_name = ws.cell(row=orig_row, column=name_col).value
                    if orig_name:
                        orig_name_str = str(orig_name).strip()
                        if orig_name_str not in name_map:
                            name_map[orig_name_str] = generate_fake_name(gender)
                        ws_new.cell(row=new_row_idx, column=name_col).value = name_map[orig_name_str]

                # 替换身份证号
                if id_col:
                    orig_id = ws.cell(row=orig_row, column=id_col).value
                    if orig_id and str(orig_id).strip():
                        if birth is None:
                            birth = date(2000, 1, 1)
                        ws_new.cell(row=new_row_idx, column=id_col).value = generate_fake_id(birth, gender)

                # 替换手机号
                if phone_col:
                    orig_phone = ws.cell(row=orig_row, column=phone_col).value
                    if orig_phone and str(orig_phone).strip():
                        ws_new.cell(row=new_row_idx, column=phone_col).value = generate_fake_phone()

                # 替换籍贯
                if origin_col:
                    orig_origin = ws.cell(row=orig_row, column=origin_col).value
                    if orig_origin and str(orig_origin).strip():
                        ws_new.cell(row=new_row_idx, column=origin_col).value = random.choice(PROVINCES_CITIES)

                # 替换入党志愿书编号
                if vol_id_col:
                    orig_vol = ws.cell(row=orig_row, column=vol_id_col).value
                    if orig_vol and str(orig_vol).strip():
                        ws_new.cell(row=new_row_idx, column=vol_id_col).value = anonymize_volunteer_id(str(orig_vol).strip())

        new_row_idx += 1

    # 调整列宽
    for col_idx in range(1, ws.max_column + 1):
        col_letter = get_column_letter(col_idx)
        # 使用原始列宽（如果有）
        orig_width = ws.column_dimensions[col_letter].width
        if orig_width:
            ws_new.column_dimensions[col_letter].width = orig_width
        else:
            ws_new.column_dimensions[col_letter].width = 15

    # 保存
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    wb_new.save(output_path)
    wb.close()
    print(f"  已保存: {output_path} ({new_row_idx - 1} 行)")


def main():
    input_dir = os.path.join(os.path.dirname(__file__), "实际数据")
    output_dir = os.path.join(os.path.dirname(__file__), "partycheck", "test_data", "real_anonymized")
    os.makedirs(output_dir, exist_ok=True)

    # 文件名映射：原始文件名 → 匿名化后文件名
    file_mapping = {
        "2025年上半年（1597人）学生入党积极分子备案表.xlsx": "积极分子_上半年_50人.xlsx",
        "2025年下半年（1402人）学生入党积极分子备案表.xlsx": "积极分子_下半年_50人.xlsx",
        "2025年全年（982人）学生发展对象备案表.xlsx": "发展对象_50人.xlsx",
        "2021年学生预备党员备案表（2880人）.xlsx": "预备党员_2021_50人.xlsx",
        "2025年全年（982人）学生预备党员备案表.xlsx": "预备党员_2025_50人.xlsx",
    }

    for orig_name, anon_name in file_mapping.items():
        input_path = os.path.join(input_dir, orig_name)
        output_path = os.path.join(output_dir, anon_name)

        if not os.path.exists(input_path):
            print(f"  跳过（文件不存在）: {orig_name}")
            continue

        process_file(input_path, output_path, max_data_rows=50)

    print(f"\n完成！匿名化文件已输出到: {output_dir}")


if __name__ == "__main__":
    main()
