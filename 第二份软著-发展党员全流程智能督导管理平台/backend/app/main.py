from datetime import datetime
from io import BytesIO
from urllib.parse import quote

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from backend.app.schemas import LedgerReportRequest

app = FastAPI(title="高校发展党员工作进度追踪与督办平台后端服务", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:5174",
        "http://localhost:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "party-member-development-supervision-backend",
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


@app.post("/api/reports/ledger/export")
def export_ledger_report(payload: LedgerReportRequest) -> StreamingResponse:
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "人员流程台账"

    headers = ["姓名", "学院", "党支部", "年级专业", "当前阶段", "当前节点", "风险状态", "材料完整率", "最近更新时间"]
    worksheet.append(headers)

    for row in payload.rows:
        worksheet.append(
            [
                row.name,
                row.college,
                row.branch,
                row.major,
                row.current_stage,
                row.current_node,
                row.risk_status,
                f"{row.material_completion_rate:.1f}%",
                row.last_updated,
            ]
        )

    header_fill = PatternFill("solid", fgColor="1D4ED8")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for column_cells in worksheet.columns:
        max_length = max(len(str(cell.value or "")) for cell in column_cells)
        column_letter = get_column_letter(column_cells[0].column)
        worksheet.column_dimensions[column_letter].width = min(max(max_length + 4, 14), 32)

    stream = BytesIO()
    workbook.save(stream)
    stream.seek(0)

    filename = f"人员流程台账_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    encoded_filename = quote(filename)
    headers_map = {"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"}

    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers_map,
    )
