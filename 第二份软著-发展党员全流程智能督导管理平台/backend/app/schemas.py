from pydantic import BaseModel, Field


class LedgerReportRow(BaseModel):
    name: str = Field(..., examples=["张明"])
    college: str = Field(..., examples=["信息工程学院"])
    branch: str = Field(..., examples=["本科生第一党支部"])
    major: str = Field(..., examples=["计算机科学与技术 2022级"])
    current_stage: str = Field(..., examples=["发展对象"])
    current_node: str = Field(..., examples=["政治审查"])
    risk_status: str = Field(..., examples=["正常"])
    material_completion_rate: float = Field(..., ge=0, le=100, examples=[92.5])
    last_updated: str = Field(..., examples=["2026-05-27"])


class LedgerReportRequest(BaseModel):
    rows: list[LedgerReportRow] = Field(default_factory=list)
