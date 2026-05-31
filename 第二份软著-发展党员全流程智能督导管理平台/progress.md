# 第二份软著进度记录

## 2026-05-27

- 建立第二份软著专用目录：`f:\Documents\ruanzhu\第二份软著-发展党员全流程智能督导管理平台`。
- 创建规划文件：`README.md`、`task_plan.md`、`findings.md`、`progress.md`。
- 初步确定后续规划方式：使用文件化规划，持续记录计划、发现和进度。
- 用户确认第二份需要更高外观上限，项目方向从 PySide6 桌面端调整为本地 Web 管理平台。
- 使用 UI/UX 设计 skill 形成初步视觉方向：数据密集型后台、政务蓝、高校管理驾驶舱、进度追踪与督办、风险预警。
- 创建文档：`docs/01_产品定位与规划草案.md`、`docs/02_UI设计系统草案.md`。
- 用户确认技术路线：先做纯前端高质量成型，再按需要补本地后端。
- 用户确认页面与流程粒度：后台首页 + 5 大阶段、25 个流程节点展开（节点数依据校内规则可配置）。
- 用户确认登录与权限方案：完整前端权限模拟。
- 用户确认演示数据规模：8 个学院、24 个党支部、约 180 名人员。
- 用户确认风险规则口径：真实规定 + 校内配置。
- 用户确认报表导出深度：后端 Excel 导出。
- 用户确认软著材料策略：沿用第一份结构，但针对第二份 Web 管理平台重新美化。
- 创建文档：`docs/03_功能模块与MVP边界.md` 至 `docs/11_开发任务拆解.md`。
- 开始 P0 工程初始化，创建 React/Vite/TypeScript 前端基础工程配置：`package.json`、`index.html`、`vite.config.ts`、`tsconfig.json`、`tailwind.config.ts`、`postcss.config.js`、`components.json`。
- 创建前端入口与基础页面：`src/main.tsx`、`src/index.css`、`src/app/App.tsx`、`src/app/router.tsx`。
- 引入 shadcn/ui 风格基础组件：`src/components/ui/button.tsx`、`src/components/ui/card.tsx`。
- 按架构文档建立 `components/`、`data/`、`features/`、`lib/`、`types/` 等基础目录和占位文件。
- 创建最小 FastAPI 后端：`backend/app/main.py`、`backend/app/schemas.py`，包含 `/health` 和人员流程台账 Excel 导出接口。
- 创建依赖与启动文件：`requirements.txt`、`scripts/start-frontend.ps1`、`scripts/start-backend.ps1`、`.gitignore`。
- 完成基础结构检查：JSON 配置可解析，后端 Python 文件语法可解析。
- 完成依赖安装：前端生成 `node_modules/` 和 `package-lock.json`，后端安装 FastAPI、uvicorn、openpyxl、pydantic 等依赖。
- 完成前端验证：TypeScript 检查通过，`npm run build` 构建通过，Vite 开发服务在 `http://127.0.0.1:5174/` 临时验证返回 200。
- 完成后端验证：FastAPI 后端可启动，`/health` 返回 200，`/api/reports/ledger/export` 返回 Excel 文件流且可被 `openpyxl` 读取。
- 验证结束后已停止临时前后端服务，释放 8000 和 5174 端口。
- 开始 P1 设计系统与应用骨架开发，升级前端路由元数据，补充菜单图标、模块分组、页面说明和权限标识。
- 创建前端权限模拟基础结构：`src/types/auth.ts`、`src/data/demoAccounts.ts`、`src/lib/auth.ts`，内置校级组织部管理员、学院党委管理员、党支部书记、专项督导查看员 4 类演示账号。
- 实现登录页：`src/features/auth/LoginPage.tsx`，支持演示账号快速填充、账号密码校验、角色说明、数据范围提示和政务蓝视觉入口。
- 实现应用骨架：`src/components/layout/AppShell.tsx`、`src/components/layout/PageHeader.tsx`，包含深色侧边栏、顶部栏、角色切换、退出登录、菜单权限过滤和数据范围提示。
- 实现通用展示组件：`src/components/data-display/KpiCard.tsx`、`src/components/status/StatusBadge.tsx`，用于首页 KPI 和风险/权限状态展示。
- 重构 `src/app/App.tsx`，接入登录态、菜单权限过滤、角色切换、首页工作台、数据范围模拟统计和各业务模块占位页。
- 修正构建配置：`npm run build` 固定使用 `vite.config.ts`，并采用 `vite build --minify false --emptyOutDir false`，规避当前 Windows 环境下默认清空/压缩输出目录导致的 Vite 无错误退出问题。
- 完成 P1 前端验证：TypeScript 检查通过，`npm run build` 构建通过。

## 下一步

- P2 已完成：建立 8 个学院、24 个党支部、180 名人员的模拟数据，并实现流程状态、逾期预警、材料完整率和学院统计聚合逻辑。
- 扩展类型文件：`src/types/member.ts`、`src/types/workflow.ts`、`src/types/supervision.ts`、`src/types/report.ts`。
- 补充数据文件：`src/data/mockColleges.ts`、`src/data/mockWorkflow.ts`、`src/data/mockMembers.ts`、`src/data/mockSupervision.ts`、`src/data/mockReports.ts`。
- 补充聚合逻辑：`src/lib/calculations.ts`，包含按账号范围过滤、阶段分布、风险计数、材料完整率、学院统计和重点风险人员排序。
- 重构 `src/app/App.tsx`，将首页、人员台账、全流程追踪、逾期督办中心、学院对比分析、合规风险自查、统计报表导出、规则配置接入 P2 数据。
- 完成 P2 验证：`.\node_modules\.bin\tsc.cmd --noEmit --pretty false` 通过，`npm run build` 通过。
- 下一步进入 P3：补充筛选交互、人员详情、Excel 导出真实按钮联调、截图素材和软著说明书内容。
- 开始 P3 交互增强：人员流程台账新增关键词、学院、党支部、当前阶段、风险状态组合筛选，支持重置筛选和显示命中数量。
- 人员流程台账新增详情面板：展示单人阶段进度、当前节点、培养联系人、责任主体、节点期限、材料完整率和督办提示。
- 报表导出完成前端真实联调：新增 `src/lib/exportUtils.ts` 导出函数，人员台账页和统计报表页可调用后端 `/api/reports/ledger/export` 下载 Excel。
- 后端 CORS 已补充兼容 `5174` 开发端口，便于本机端口占用时继续联调。
- 创建 `materials/P3_截图清单与说明书要点.md`，记录截图清单、功能说明书要点和本轮验证记录。
- 完成 P3 本轮验证：`.\node_modules\.bin\tsc.cmd --noEmit --pretty false` 通过，`npm run build` 通过；后端导出函数直接调用返回 200、Excel MIME 类型和中文文件名下载头。

## 2026-05-28

- 根据指导老师意见，软件名称正式调整为“高校发展党员工作进度追踪与督办平台”，以加大三份软著之间的差异化。
- 同步修订规划文档中的模块与场景表述：“智能督导/逾期督导/督导任务/督导清单/督导记录”统一调整为“进度督办/逾期督办/督办任务/督办清单/督办记录”。
- 依据老师黄色高亮意见修订表述细节：“学院党委或党总支” → “学院党委（党总支）”、“可视化窗口” → “可视化界面”、“学校组织部” → “校党委组织部”、“支部管理员” → “党支部管理员”；在首次出现“25 个流程节点”处补充“依据校内规则可配置”口径。
- 同步修订 README、task_plan、findings 与 docs/01-11 全部规划文档，保持与新名称、新口径一致。
- 新增脚本 `scripts/generate_planning_docx.py`，基于 `python-docx` 1.2 将 README、task_plan、findings 与 docs/01-11 全部规划合并导出为统一风格的 Word：每章独立 `materials/docx/00_项目说明.docx`、`materials/docx/01_产品定位与规划草案.docx` 至 `materials/docx/11_开发任务拆解.docx`，以及合订本 `materials/docx/高校发展党员工作进度追踪与督办平台-项目规划合订本.docx`。样式约定：A4 + 标准页边距、一级标题黑体 16pt 居中、二级标题黑体 14pt、三级标题黑体 12pt、正文宋体小四 1.5 倍行距首行缩进 2 字符、表格表头政务蓝填充 + 白字、内容行隔行浅蓝。
- 验证：`python scripts/generate_planning_docx.py` 一次跑通，生成 13 份 docx；合订本 1710 段、9 张表格，封面、项目说明、阶段计划摘要表与 11 章正文均可正常加载。
- 进一步计划：前后端代码中的模块名、页面标题、资源名称与软件名称按后续设计同步调整，不阻塞当前转换处理。

## 2026-05-29

- 进入软著材料阶段：核对实际实现（4 个演示账号、8 个路由、5 阶段 25 节点、风险阈值口径、4 类报表与导出接口），确保说明书与代码一致。
- 撰写软件使用说明书 `materials/02_使用说明书/高校发展党员工作进度追踪与督办平台-软件使用说明书.md`：含软件概述、运行环境、安装启动、登录与角色权限、八大功能模块、五阶段二十五节点表、风险判定规则、常见问题与演示数据规模附录，共 15 章。
- 落实 2026-05-28 遗留的代码改名同步：将前后端代码、页面标题、`index.html` 标题、后端 FastAPI 服务标题统一更新为“高校发展党员工作进度追踪与督办平台”，并把代码内“督导”全部改为“督办”（含 `App.tsx`、`LoginPage.tsx`、`AppShell.tsx`、`router.tsx`、`auth.ts`、`demoAccounts.ts`、`mockReports.ts` 与 `backend/app/main.py`）。
- 演示账号文案同步：`专项督导查看员`→`专项督办查看员`、`党委组织部督导组`→`党委组织部督办组`、`督导员`→`督办员`；侧边栏品牌名 `党员发展督导平台`→`党员发展督办平台`。
- 校验：`src` 与 `backend` 全局检索已无“督导”及旧软件名残留；`dist/index.html` 为旧构建产物，将在下次 `npm run build` 重新生成。
- 待确认：导航分区名“督办预警”、侧边栏简称“党员发展督办平台”为本轮按“督导→督办”口径做的命名，如老师另有规范名称可再调整。

## 2026-05-29（材料补充）

- 补齐软著申请表信息材料：创建 `materials/01_申请表信息/高校发展党员工作进度追踪与督办平台-申请表信息草稿.md`，包含软件基本信息、开发目的、主要功能、技术特点、创新点与应用价值、软硬件环境、版本说明和申请表精简版描述。
- 补齐代码说明材料：创建 `materials/03_代码文档/高校发展党员工作进度追踪与督办平台-代码说明.md`，梳理前后端代码结构、核心模块、业务流程和软著代码页组织建议。
- 补齐技术说明材料：创建 `materials/05_技术说明/高校发展党员工作进度追踪与督办平台-技术说明.md`，说明系统架构、运行结构、技术栈、数据模型、权限机制、风险规则、导出流程和扩展方向。
- 校验：`materials` 目录全局检索已无旧软件名及“督导”残留，全部统一为“高校发展党员工作进度追踪与督办平台”和“督办”口径。

## 2026-05-29（截图材料）

- 创建 `materials/04_界面截图/截图采集说明.md`，明确截图用途、采集环境、推荐截图清单和注意事项。
- 使用本地前端服务 `http://127.0.0.1:5174` 与 Playwright 自动化采集 10 张核心页面截图：登录页、首页驾驶舱、人员流程台账、人员详情面板、全流程追踪、逾期督办中心、学院对比分析、合规风险自查、统计报表导出、规则配置。
- 创建 `materials/04_界面截图/截图索引.md`，记录截图文件、说明书对应章节、展示重点、采集信息和软著说明书引用建议。
- 校验：截图目录已生成 10 张 `.png` 文件；页面标题为“高校发展党员工作进度追踪与督办平台”；控制台仅有 favicon 404 与浏览器自动填充提示，不影响截图内容。

## 2026-05-29（最终归档）

- 创建 `materials/06_最终归档/高校发展党员工作进度追踪与督办平台-材料归档清单.md`，汇总软件基本信息、申报材料清单、截图清单、源代码目录清单和建议最终提交材料包结构。
- 创建 `materials/06_最终归档/高校发展党员工作进度追踪与督办平台-材料自检表.md`，覆盖命名口径、材料完整性、功能覆盖、技术一致性、截图质量和后续提交前建议。
- 校验：`materials` 目录全局检索无旧软件名和旧术语残留；`06_最终归档` 目录下归档清单与自检表均已生成。
