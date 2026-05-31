# 学生入党积极分子备案管理系统

基于 React + Express + Prisma 的入党积极分子信息管理系统。

## 功能特性

- ✅ 在线填表 - 表单校验、字段提示
- ✅ 自动校验 - 前后端双重校验
- ✅ Excel 导出 - 按原表格式导出
- ✅ 数据看板 - 统计图表可视化
- ✅ 测试数据生成器 - 批量生成模拟数据

## 技术栈

- **前端**: React 18 + TypeScript + Ant Design + ECharts
- **后端**: Express + Prisma + SQLite
- **构建**: Vite + pnpm workspace

## 快速开始

### 1. 安装依赖

```bash
pnpm install
```

### 2. 初始化数据库

```bash
# 复制环境变量文件
cp packages/server/.env.example packages/server/.env

# 执行数据库迁移
pnpm db:migrate
```

### 3. 启动开发服务器

```bash
pnpm dev
```

- 前端: http://localhost:5173
- 后端: http://localhost:3001

## 项目结构

```
mh-party-activist/
├── packages/
│   ├── shared/          # 共享模块（类型、Schema、常量）
│   ├── server/          # 后端服务
│   └── web/             # 前端应用
└── docs/                # 项目文档
```

## 常用命令

```bash
pnpm dev           # 启动前后端开发服务器
pnpm dev:server    # 仅启动后端
pnpm dev:web       # 仅启动前端
pnpm build         # 构建所有包
pnpm db:migrate    # 数据库迁移
pnpm db:seed       # 数据库种子数据
```
