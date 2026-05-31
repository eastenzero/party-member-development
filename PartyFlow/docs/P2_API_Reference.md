# PartyCheck 本地 API 接口规范 (FastAPI 预留)

> 本文档为 P2 阶段“前端替换接口预留”任务产出。
> 旨在将现有 `app/` 层的 Python 服务封装为标准化的 RESTful API，为后续切换至 Tauri / Electron / Web 前端做准备。

---

## 1. 基础说明

- **基础路径 (Base URL)**: `http://localhost:8000/api/v1`
- **通信格式**: `application/json` (除文件上传外)
- **状态码**:
  - `200 OK`: 请求成功
  - `400 Bad Request`: 参数错误或业务校验失败
  - `500 Internal Server Error`: 服务器内部错误

---

## 2. 核心业务接口

### 2.1 文件处理与校验

#### 📤 导入并校验文件
**`POST /validation/process`**

- **说明**: 上传 Excel 备案表，自动执行模板识别、数据规范化、规则校验。
- **请求格式**: `multipart/form-data`
  - `file`: Excel 文件对象 (`.xlsx`, `.xls`)
- **响应格式**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "session_id": "uuid-xxx-yyy",
    "file_name": "软件学院积极分子备案表.xlsx",
    "table_type": "activist",
    "table_type_name": "学生入党积极分子备案表",
    "stats": {
      "total_count": 120,
      "normal_count": 115,
      "issue_count": 5,
      "critical_count": 2,
      "warning_count": 3
    }
  }
}
```

#### 📊 获取校验结果详情
**`GET /validation/result/{session_id}`**

- **说明**: 获取特定校验会话的完整数据（包括原始数据、异常列表）。
- **响应格式**:
```json
{
  "code": 200,
  "data": {
    "headers": ["序号", "姓名", "身份证号", "..."],
    "normalized_data": [...],
    "issues": [
      {
        "row_index": 2,
        "person_name": "张三",
        "field_name": "身份证号",
        "severity": "critical",
        "message": "身份证号位数不足18位",
        "suggestion": "请核实身份证号",
        "rule_basis": "..."
      }
    ]
  }
}
```

#### 🔧 自动修正低风险错误
**`POST /validation/autofix/{session_id}`**

- **说明**: 自动应用规范化层生成的安全修复（如去除多余空格、全角转半角）。
- **响应格式**:
```json
{
  "code": 200,
  "data": {
    "fixed_count": 12,
    "stats": { ...最新的统计数据... }
  }
}
```

### 2.2 数据导出

#### 📥 导出处理结果
**`POST /export/{session_id}`**

- **说明**: 将校验结果导出为 Excel。
- **请求体**:
```json
{
  "export_type": "marked", // normalized | marked | issues
  "output_dir": "C:/Downloads" // 如果是纯Web可能返回文件流
}
```
- **响应**: 如本地桌面架构则返回成功状态；Web 架构则直接返回文件流 (`application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`)

---

## 3. 统计与仪表盘接口

#### 📈 获取仪表盘数据
**`GET /stats/dashboard`**

- **响应格式**:
```json
{
  "code": 200,
  "data": {
    "today": {
      "run_count": 5,
      "processed_count": 800,
      "issue_count": 45
    },
    "total": {
      "total_runs": 120,
      "total_processed": 15000,
      "total_issues": 320
    },
    "table_type_dist": [
      {"table_type_name": "积极分子备案表", "count": 60},
      {"table_type_name": "发展对象备案表", "count": 40}
    ],
    "daily_trend": [
      {"stat_date": "2023-10-01", "processed_count": 120, "issue_count": 5}
    ]
  }
}
```

#### 📜 获取操作日志
**`GET /stats/logs?limit=20`**

- **响应格式**:
```json
{
  "code": 200,
  "data": [
    {
      "id": 1,
      "file_name": "...",
      "table_type_name": "...",
      "created_at": "2023-10-08T10:00:00"
    }
  ]
}
```

---

## 4. 规则配置接口

#### 🎛️ 获取规则列表
**`GET /rules?table_type=activist`**

#### ⚙️ 更新规则状态
**`PUT /rules/{rule_code}/status`**
- **请求体**: `{"enabled": false}`
