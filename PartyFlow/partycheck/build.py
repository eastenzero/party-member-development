"""
build.py — PyInstaller 打包脚本

用法:
    python build.py

生成结果:
    dist/党务智检/党务智检.exe
"""

import os
import sys
import subprocess
import shutil

# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(BASE_DIR, "dist")
BUILD_DIR = os.path.join(BASE_DIR, "build")

APP_NAME = "党务智检"
MAIN_SCRIPT = os.path.join(BASE_DIR, "main.py")


def check_pyinstaller():
    """检查 PyInstaller 是否安装"""
    try:
        import PyInstaller
        print(f"✅ PyInstaller 版本: {PyInstaller.__version__}")
        return True
    except ImportError:
        print("❌ PyInstaller 未安装，正在安装...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller 安装完成")
        return True


def clean_build():
    """清理旧的构建文件"""
    for d in [DIST_DIR, BUILD_DIR]:
        if os.path.exists(d):
            shutil.rmtree(d)
            print(f"🗑️ 已清理: {d}")


def build():
    """执行打包"""
    print("=" * 60)
    print(f"🔨 开始构建 {APP_NAME}")
    print("=" * 60)

    # 检查依赖
    check_pyinstaller()

    # 清理
    clean_build()

    # 收集需要打包的数据文件
    # 格式: (源路径, 在打包后的目标相对路径)
    datas = [
        # QSS 主题文件
        (os.path.join(BASE_DIR, "ui", "theme.qss"), "ui"),
        # 配置文件
        (os.path.join(BASE_DIR, "infra", "config", "field_mapping.json"), os.path.join("infra", "config")),
        (os.path.join(BASE_DIR, "infra", "config", "field_aliases.json"), os.path.join("infra", "config")),
        (os.path.join(BASE_DIR, "infra", "config", "rules.json"), os.path.join("infra", "config")),
    ]

    # 构建 --add-data 参数
    add_data_args = []
    for src, dst in datas:
        if os.path.exists(src):
            add_data_args.extend(["--add-data", f"{src};{dst}"])
            print(f"  📦 包含资源: {os.path.basename(src)} → {dst}")
        else:
            print(f"  ⚠️ 资源不存在, 跳过: {src}")

    # 需要的隐式导入 (PyInstaller 可能无法自动检测)
    hidden_imports = [
        "PySide6.QtWidgets",
        "PySide6.QtCore",
        "PySide6.QtGui",
        "matplotlib",
        "matplotlib.backends.backend_qtagg",
        "matplotlib.figure",
        "openpyxl",
        "sqlite3",
    ]

    hidden_import_args = []
    for mod in hidden_imports:
        hidden_import_args.extend(["--hidden-import", mod])

    # 构建命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",           # 不确认覆盖
        "--windowed",            # 无控制台窗口 (GUI 模式)
        "--name", APP_NAME,      # 应用名称
        "--clean",               # 清理临时文件
        *add_data_args,          # 数据文件
        *hidden_import_args,     # 隐式导入
        # 排除不需要的大模块以减小体积
        "--exclude-module", "tkinter",
        "--exclude-module", "unittest",
        "--exclude-module", "test",
        "--exclude-module", "numpy.tests",
        # 路径
        "--paths", BASE_DIR,
        "--distpath", DIST_DIR,
        "--workpath", BUILD_DIR,
        MAIN_SCRIPT,
    ]

    print(f"\n🚀 执行打包命令...")
    print(f"  {' '.join(cmd[:10])} ...")

    result = subprocess.run(cmd, cwd=BASE_DIR)

    if result.returncode == 0:
        exe_path = os.path.join(DIST_DIR, APP_NAME, f"{APP_NAME}.exe")
        if os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)
            print(f"\n{'=' * 60}")
            print(f"✅ 构建成功！")
            print(f"{'=' * 60}")
            print(f"  📁 输出目录: {os.path.join(DIST_DIR, APP_NAME)}")
            print(f"  📄 可执行文件: {exe_path}")
            print(f"  📏 文件大小: {size_mb:.1f} MB")
            print(f"\n  💡 提示: 将整个 '{APP_NAME}' 文件夹发送给用户即可使用")

            # 在输出目录中创建 data 子目录用于运行时存储
            data_dir = os.path.join(DIST_DIR, APP_NAME, "data")
            os.makedirs(data_dir, exist_ok=True)
            os.makedirs(os.path.join(data_dir, "backups"), exist_ok=True)
            os.makedirs(os.path.join(data_dir, "logs"), exist_ok=True)
            print(f"  📂 已创建运行时数据目录: {data_dir}")
        else:
            print(f"\n❌ 构建可能存在问题, 未找到输出文件: {exe_path}")
    else:
        print(f"\n❌ 构建失败 (返回码: {result.returncode})")

    return result.returncode


if __name__ == "__main__":
    sys.exit(build())
