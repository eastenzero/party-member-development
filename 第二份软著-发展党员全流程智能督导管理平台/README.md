# 高校发展党员工作进度追踪与督办平台

本目录用于集中存放第二份软著项目的规划文档、开发代码、截图素材和申报材料。

## 目录结构

- `docs/`：需求规划、产品设计、架构设计、使用说明等文档。
- `src/`：前端软件源代码。
- `backend/`：最小 FastAPI 后端服务，用于健康检查和 Excel 报表导出。
- `scripts/`：本地启动脚本。
- `materials/`：软著申报相关材料、截图、代码文档和归档文件。
- `task_plan.md`：阶段计划与关键问题。
- `findings.md`：调研结论、设计决策和重要发现。
- `progress.md`：开发过程记录。

## 当前定位

本项目拟建设一套面向高校党委组织部的发展党员工作进度追踪与督办平台，重点体现人员台账、流程进度、逾期督办、学院对比、合规自查和报表导出能力。

## P0 工程初始化与 P1 应用骨架

前端采用 React + Vite + TypeScript + Tailwind CSS + shadcn/ui 风格组件 + Recharts + Lucide React。

后端采用 FastAPI + openpyxl，首期提供：

- `/health`：健康检查接口。
- `/api/reports/ledger/export`：人员流程台账 Excel 导出接口。

P1 已完成前端应用骨架：

- 登录页与 4 类演示账号。
- 深色侧边栏、顶部栏、内容区布局。
- 前端菜单权限过滤与数据范围提示。
- 首页 KPI、阶段分布图、逾期督办摘要。
- 各业务模块占位页与账号能力展示。

## 本地启动

首次运行前安装依赖：

```powershell
npm install
python -m pip install -r requirements.txt
```

启动前端：

```powershell
npm run dev
```

如本机 `5173` 端口已被占用，可临时指定其他端口：

```powershell
npm run dev -- --host 127.0.0.1 --port 5174 --strictPort
```

启动后端：

```powershell
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

或使用脚本：

```powershell
./scripts/start-frontend.ps1
./scripts/start-backend.ps1
```

## P0 验证状态

- 前端依赖安装完成，已生成 `node_modules/` 和 `package-lock.json`。
- TypeScript 检查通过。
- `npm run build` 构建通过。
- Vite 开发服务临时验证返回 200。
- FastAPI 后端可启动，`/health` 返回 200。
- Excel 导出接口返回 `.xlsx` 文件流，并可被 `openpyxl` 正常读取。

## P1 验证状态

- 登录页、应用骨架、顶部栏、侧边栏、角色切换和菜单权限过滤已实现。
- 演示账号：`school_admin`、`college_admin`、`branch_secretary`、`auditor`，默认密码均为 `123456`。
- 当前 Windows 环境下构建脚本固定使用 `vite.config.ts`，并采用非压缩、保留输出目录参数以保证稳定构建。
- `npm run build` 已验证通过。
