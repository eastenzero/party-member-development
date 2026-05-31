export interface SupervisionTask {
  id: string;
  memberId: string;
  memberName: string;
  title: string;
  college: string;
  branch: string;
  currentStage: string;
  currentNode: string;
  level: "提醒" | "预警" | "逾期";
  dueDate: string;
  overdueDays: number;
  materialCompletionRate: number;
  status: "待处理" | "处理中" | "已完成";
}
