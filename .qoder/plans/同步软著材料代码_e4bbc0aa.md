# 同步 PartyCheck 代码至软著材料版本

## 背景

软著材料 `02-源代码清单.txt` 中包含 26 个文件的较新版本代码。之前另一个 AI 修改 UI 时将代码还原到了旧版本。需要将当前项目代码同步到软著材料版本，同时保留我新增的功能（发展阶段面板按钮、仪表盘流程图数据对接）。

## 范围分析

源代码清单包含以下文件（共 26 个）：

**后端 app 层（6 个）**：
- `app/__init__.py`, `app/export_service.py`, `app/import_service.py`
- `app/rule_config_service.py`, `app/stats_service.py`, `app/validation_service.py`

**后端 core 层（7 个）**：
- `core/__init__.py`, `core/date_utils.py`, `core/field_mapper.py`
- `core/id_validator.py`, `core/issue_builder.py`, `core/metrics.py`
- `core/normalizer.py`, `core/rule_engine.py`

**前端 UI（8 个）**：
- `ui/pages/validation_page.py`（需与我的改动合并）
- `ui/theme.qss`（当前 580 行 vs 清单约 498 行，配色描述不同）
- `ui/widgets/__init__.py`, `ui/widgets/file_picker.py`
- `ui/widgets/fix_preview_dialog.py`, `ui/widgets/message_panel.py`
- `ui/widgets/result_table.py`, `ui/widgets/stat_card.py`

**其他（3 个）**：
- `build.py`, `clean_ui.py`, `cli.py`

**源代码清单中不包含但当前项目中存在的文件（保持不动）**：
- `ui/main_window.py`, `ui/pages/dashboard_page.py`, `ui/pages/import_page.py`
- `ui/pages/issues_page.py`, `ui/pages/export_page.py`, `ui/pages/rules_page.py`, `ui/pages/stats_page.py`
- `ui/widgets/member_stage_panel.py`, `ui/widgets/stage_flow_widget.py`（新功能）
- `core/template_detector.py`, `core/splitter.py`, `core/validators/*`
- `infra/` 目录全部文件

## 执行计划

### Task 1: 编写提取脚本，从源代码清单中提取所有文件的较新版本内容

编写 Python 脚本解析 `02-源代码清单.txt`，去掉行号前缀，提取每个文件的完整内容，输出到临时目录供对比。

### Task 2: 自动对比所有文件差异

对提取出的每个文件与当前 `partycheck/` 目录下的对应文件做 diff，生成差异报告，确定哪些文件需要更新。

### Task 3: 同步后端代码（app/ + core/ 层）

将差异文件逐一用软著材料版本覆盖。对于 `core/rule_engine.py`，需注意当前版本可能包含规则更新（DEV_VOTE_MAJORITY、PRE_DEV_2M 相关改动），需手动合并。

### Task 4: 同步前端 UI 代码

- `ui/theme.qss`：替换为软著材料版本
- `ui/widgets/*`：替换为软著材料版本
- `ui/pages/validation_page.py`：以软著材料版本为基础，重新添加"查看发展阶段"按钮和相关逻辑

### Task 5: 同步其他文件

- `build.py`, `clean_ui.py`, `cli.py`

### Task 6: 编译验证 + Git 提交

确认所有 Python 文件无语法错误，功能完整后提交。

## 执行方式

由于涉及 26 个文件的提取、对比和同步，工作量较大。计划：
1. 先写脚本自动提取和对比（Task 1-2）
2. 根据差异报告决定哪些文件需要更新
3. 批量替换差异不大的文件，手动合并有冲突的文件（如 validation_page.py、rule_engine.py）
