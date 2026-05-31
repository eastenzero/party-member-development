export type RiskStatus = "正常" | "提醒" | "预警" | "逾期";

export function getRiskStatus(overdueDays: number): RiskStatus {
  if (overdueDays >= 15) {
    return "逾期";
  }

  if (overdueDays >= 7) {
    return "预警";
  }

  if (overdueDays >= 1) {
    return "提醒";
  }

  return "正常";
}
